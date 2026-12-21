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
