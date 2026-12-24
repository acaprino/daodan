"""Small Step 4 regressions from the module-discovery benchmark. No build tool runs here."""
from types import SimpleNamespace

import pytest

from daodan.core import build_units
from daodan.core.premap import maven, python_tests, uv


def test_ordinary_python_module_named_setup_does_not_claim_its_directory():
    source = '''# setup(name="example")
message = "setup()"
def setup():
    return configure()
'''
    assert build_units._setup_py(None, "pages/setup.py", source) == []


@pytest.mark.parametrize("source", ["setup()", "setuptools.setup(name=read_name())", "setup()\nsetup()"])
def test_setup_call_without_a_static_name_still_declares_a_unit(source):
    [unit] = build_units._setup_py(None, "pkg/setup.py", source)
    assert unit["directory"] == "pkg"
    assert unit["name"] is None
    assert any(g["kind"] == "not_executed" for g in unit["gaps"])


def test_python_tests_use_the_enclosing_package_for_an_ordinary_setup_module():
    files = {"pkg/setup.py": 'setuptools.setup(name="pkg")', "pkg/pages/setup.py": "def setup(): pass",
             "pkg/pages/tests/conftest.py": ""}
    inventory = SimpleNamespace(files=files, text=files.__getitem__)
    result = python_tests.run(SimpleNamespace(inventory=inventory))
    [entry] = result["facts"]["tests"]
    assert (entry["root"], entry["args"]) == ("pkg", ["pages/tests"])


def test_uv_keeps_unversioned_roots_and_children_and_their_own_edges():
    lock = ''.join(f'[[packages]]\nname = "{name}"\ndirectory = {{ path = "{name}" }}\n'
                   for name in ("app", "lib", "core"))
    tree = ("app v1.0\n└── lib[web] (*)\nlib\n├── core (extra: web)\n└── external v1.0\n"
            "core\n(*) Package tree already displayed\n")
    commands = [{"argv": argv, "cwd": "."} for argv in (uv.EXPORT, uv.TREE)]
    results = [{"returncode": 0, "stdout": text, "stderr": ""} for text in (lock, tree)]
    result = uv.read(None, commands, results)
    assert not result["gaps"]
    assert {u["name"]: u["depends_on"] for u in result["facts"]["units"]} == {
        "app": ["lib"], "lib": ["core"], "core": []}


def test_uv_directory_qualifies_only_a_direct_dependency():
    lock = ''.join(f'[[packages]]\nname = "{name}"\ndirectory = {{ path = "{path}" }}\n'
                   for name, path in (("app", "."), ("lib", "../lib"), ("lib", ".././lib"), ("unused", "../other")))
    commands = [{"argv": argv, "cwd": "apps/run"} for argv in (uv.EXPORT, uv.TREE)]
    results = [{"returncode": 0, "stdout": text, "stderr": ""} for text in (lock, "app\n└── lib\n")]
    record = uv.read(None, commands, results)
    app = next(u for u in record["facts"]["units"] if u["name"] == "app")
    assert app["depends_on"] == ["lib"]
    assert app["dependency_roots"] == {"lib": "apps/lib"}
    assert not record["gaps"]

    # Two distinct directories in the same export are ambiguous even with this tree.
    results[0]["stdout"] += '[[packages]]\nname = "lib"\ndirectory = { path = "../copy" }\n'
    record = uv.read(None, commands, results)
    units = record["facts"]["units"]
    assert sorted(u["root"] for u in units if u["name"] == "lib") == ["apps/copy", "apps/lib"]
    assert not any(u.get("depends_on") or u.get("dependency_roots") for u in units)
    assert [g["kind"] for g in record["gaps"]] == ["model_partial"]


def test_uv_export_alone_establishes_no_dependency():
    lock = '[[packages]]\nname = "library"\ndirectory = { path = "lib" }\n'
    commands = [{"argv": a, "cwd": "."} for a in (uv.EXPORT, uv.TREE)]
    answers = [{"returncode": 0, "stdout": lock}, {"returncode": 1, "stderr": "tree failed"}]
    result = uv.read(None, commands, answers)
    [unit] = result["facts"]["units"]
    assert not unit.get("depends_on") and not unit.get("dependency_roots")
    assert [g["kind"] for g in result["gaps"]] == ["model_failed"]


def test_uv_group_roots_and_diagnostics_do_not_create_packages():
    tree = "lint (group: dev)\napp v1\n└── lib v2\nResolved 3 packages in 1ms\n(*) Package tree already displayed\n"
    assert uv._tree(tree) == {uv.VIRTUAL: ["lint"], "app": ["lib"]}


@pytest.mark.parametrize("core", ["core", "core/pom.xml"])
def test_maven_members_come_from_each_aggregator_even_if_a_leaf_is_first(core):
    def project(name, folder, *modules):
        entries = "".join(f"<module>{path}</module>" for path in modules)
        return (f"<project><groupId>g</groupId><artifactId>{name}</artifactId>"
                f"<build><directory>/repo/{folder}/target</directory></build>"
                f"<modules>{entries}</modules></project>")

    projects = [project("leaf", "app/samples/web"), project("root", "app", "./samples", core),
                project("core", "app/core"), project("samples", "app/samples", "web")]
    context = SimpleNamespace(inventory=SimpleNamespace(directories=set()))
    for order in (projects, reversed(projects)):
        pom = '<projects xmlns="http://maven.apache.org/POM/4.0.0">' + "".join(order) + "</projects>"
        result = maven.read(context, [{"cwd": "app"}], [{"root": "/repo", "stdout": pom, "returncode": 0}])
        assert not result["gaps"]
        assert result["facts"]["workspace"] == [
            {"tool": "maven", "root": "app", "members": ["app/core", "app/samples"]},
            {"tool": "maven", "root": "app/samples", "members": ["app/samples/web"]}]


def test_maven_missing_module_is_a_gap_without_a_fabricated_membership():
    pom = """<project xmlns="http://maven.apache.org/POM/4.0.0">
      <groupId>g</groupId><artifactId>app</artifactId>
      <build><directory>/repo/target</directory></build>
      <modules><module>missing</module></modules>
    </project>"""
    context = SimpleNamespace(inventory=SimpleNamespace(directories=set()))
    result = maven.read(context, [{"cwd": "."}], [{"root": "/repo", "stdout": pom, "returncode": 0}])
    assert "workspace" not in result["facts"]
    [gap] = result["gaps"]
    assert (gap["path"], gap["kind"]) == ("pom.xml", "model_partial")


def test_setup_py_distinguishes_packaging_calls_and_resolves_if_main_constants(tmp_path):
    from daodan.core import premap, python_manifests, snapshot

    for non_packaging in (
        "import django\ndjango.setup()\n",
        "class App:\n    def init(self):\n        self.setup()\n",
        "helper.setup(name='fake')\n",
    ):
        assert python_manifests.document(None, "setup.py", non_packaging) is None
        assert build_units._setup_py(None, "app/setup.py", non_packaging) == []

    assert python_manifests.document(None, "setup.py", "import setuptools as st\nst.setup(name='aliased')\n") == {
        "name": "aliased"}
    assert python_manifests.document(None, "setup.py", "from distutils import core\ncore.setup(name='legacy')\n") == {
        "name": "legacy"}
    main_guard = 'NAME = "guarded"\nif __name__ == "__main__":\n    setup(name=NAME)\n'
    assert python_manifests.document(None, "setup.py", main_guard) == {"name": "guarded"}

    proj = tmp_path / "proj"
    proj.mkdir()
    (proj / "pyproject.toml").write_text('[project]\nname = "web"\nversion = "1.0"\n', encoding="utf-8")
    (proj / "setup.py").write_text("import django\ndjango.setup()\n", encoding="utf-8")
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(proj, manifest)
    record = premap.write(manifest, sources=(premap.module_graph, premap.python_build))
    assert not [g for g in record["gaps"] if g["kind"] == "not_executed" and g.get("path") == "setup.py"]


def test_terraform_interpolated_and_null_sources_are_not_treated_as_literals():
    interpolated = 'module "env" {\n  source = "./modules/${var.env}"\n}\n'
    null_source = 'module "empty" {\n  source = null\n}\n'
    literal = 'module "net" {\n  source = "./modules/net"\n}\n'
    [unit] = build_units._terraform(None, "infra/main.tf", interpolated + null_source + literal)
    assert unit["members"] == ["./modules/net"]
    assert unit["path_dependencies"] == [{"name": "net", "path": "infra/modules/net"}]
    assert len([g for g in unit["gaps"] if g["kind"] == "manifest_partial"]) == 1
    for bad in (interpolated, null_source):
        [bad_unit] = build_units._terraform(None, "infra/main.tf", bad)
        assert bad_unit["members"] == []
        assert bad_unit["path_dependencies"] == []
        assert len([g for g in bad_unit["gaps"] if g["kind"] == "manifest_partial"]) == 1


def test_markdown_heading_evidence_ignores_fenced_code_comments():
    from daodan.core.module_records import _evidence

    doc = "```bash\n# Deploy\necho hi\n```\n\n## Deploy\n\nRelease\n-------\n"
    inv = SimpleNamespace(headers={"README.md": {"lines": 9}}, text=lambda _: doc, absence=lambda _: "missing")
    assert _evidence(inv, "README.md#deploy") == {"path": "README.md", "line": 6, "resolved": True}
    assert _evidence(inv, "README.md#release") == {"path": "README.md", "line": 8, "resolved": True}
    assert not _evidence(inv, "README.md#missing")["resolved"]


def test_uv_virtual_group_children_are_not_promoted_to_direct_dependencies():
    tree = "typer v0.12.0 (group: dev)\n├── rich v13.7.0\n└── click v8.1.7\nwarning\napp v1.0\n└── lib v0.1\n"
    assert uv._tree(tree, known={"app", "lib"}) == {uv.VIRTUAL: ["typer"], "app": ["lib"]}


def test_maven_deduplicates_shared_modules_across_reactors_and_recovers_from_bad_xml():
    def pom(name, folder, *modules):
        entries = "".join(f"<module>{m}</module>" for m in modules)
        return (f"<project><groupId>g</groupId><artifactId>{name}</artifactId>"
                f"<build><directory>/repo/{folder}/target</directory></build>"
                f"<modules>{entries}</modules></project>")

    reactor_a = ('<projects xmlns="http://maven.apache.org/POM/4.0.0">'
                 + pom("a", "a", "../shared") + pom("shared", "shared") + "</projects>")
    reactor_b = ('<projects xmlns="http://maven.apache.org/POM/4.0.0">'
                 + pom("b", "b", "../shared") + pom("shared", "shared") + "</projects>")
    context = SimpleNamespace(
        inventory=SimpleNamespace(directories=set(), files=["a/pom.xml", "b/pom.xml", "shared/pom.xml"]))
    result = maven.read(
        context,
        [{"cwd": "broken"}, {"cwd": "a"}, {"cwd": "b"}],
        [
            {"root": "/repo", "stdout": "<project><broken", "stderr": "", "returncode": 0},
            {"root": "/repo", "stdout": reactor_a, "stderr": "", "returncode": 0},
            {"root": "/repo", "stdout": reactor_b, "stderr": "", "returncode": 0},
        ],
    )
    assert [u["root"] for u in result["facts"]["units"]] == ["a", "shared", "b"]
    assert [g["kind"] for g in result["gaps"]] == ["model_failed"]
    assert result["gaps"][0]["path"] == "broken"
