"""Declared Python packages and the boundary between the host and uv's frozen model."""
from __future__ import annotations

import subprocess

import pytest

from daodan.core import build_units, premap, python_manifests, snapshot
from daodan.core.premap import origins


def _scan(tmp_path, files, runner=None):
    project = tmp_path / "project"
    for relative, content in files.items():
        path = project / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    sources = (premap.module_graph, premap.python_build, premap.requirements, premap.python_tests, premap.uv)
    result = premap.write(manifest, sources=sources, runner=runner)
    assert not [gap for gap in result["gaps"] if gap["kind"] == "source_failed"]
    return result


def test_setup_uses_only_keywords_of_a_real_call_and_never_runs_the_file(tmp_path):
    flag = tmp_path / "executed"
    source = f"""from setuptools import setup
open({str(flag)!r}, 'w')
# setup(name='wrong', package_dir={{'': 'comments'}})
text = "package_dir={{'': 'string'}}"
other(package_dir={{'': 'other'}})
PKG = 'actual'
def local():
    PKG = 'shadow'
setup(
    name=PKG,
    package_dir={{
        'vendor': 'private',
        '': 's' 'rc',
    }},
)
"""
    record = _scan(tmp_path, {"setup.py": source, "src/actual/__init__.py": ""})
    [unit] = record["units"]
    assert not flag.exists()
    assert unit["name"] == "actual" and unit["source_roots"] == ["src"]
    assert unit["config"]["package_dir"] == {"vendor": "private", "": "src"}


def test_setup_in_a_function_does_not_inherit_a_shadowed_global(tmp_path):
    record = _scan(tmp_path, {"setup.py": 'PKG = "outer"\ndef build(PKG):\n    setup(name=PKG)\n'})
    [unit] = record["units"]
    assert unit.get("name") is None
    assert any(g.get("cause") == "no static name" and g["remedy"] for g in record["gaps"])


@pytest.mark.parametrize("change", [
    'NAME += "-gpu"', 'if extra:\n    NAME = "b"', "from conf import NAME", "NAME, OTHER = names()",
    "def rename():\n    global NAME\n    NAME = 'b'", "for NAME in names():\n    pass", "from conf import *"])
def test_a_name_the_file_can_rebind_is_no_constant(change):
    source = f'NAME = "a"\n{change}\nsetup(name=NAME, version=VERSION)\n'
    expected = {"name": None, "version": None if "*" in change else "1"}
    assert python_manifests.setup_keywords('VERSION = "1"\n' + source) == expected


def test_a_constant_is_bound_once_before_the_call_and_a_read_list_is_no_constant():
    source = ('NAME = "a"\nSLUG = NAME.lower()\nlog(NAME=SLUG, value=self.NAME)\n'
              'def build(NAME):\n    return NAME\n'
              'REQUIRES = ["x"]\nEXTRAS = ["y"]\nEXTRAS.append("z")\n'
              'setup(name=NAME, install_requires=REQUIRES, tests_require=EXTRAS, version=VERSION)\nVERSION = "1"\n')
    assert python_manifests.setup_keywords(source) == {
        "name": "a", "install_requires": ["x"], "tests_require": None, "version": None}


def test_dynamic_dependencies_and_a_requirements_file_directive_are_gaps(tmp_path):
    record = _scan(tmp_path, {
        "pyproject.toml": '[project]\nname = "app"\ndynamic = ["dependencies", "version"]\n',
        "legacy/setup.cfg": "[metadata]\nname = legacy\n[options]\ninstall_requires = file: requirements.txt\n"})
    dynamic = [g for g in record["gaps"] if g["kind"] == "not_executed" and g["path"] == "pyproject.toml"]
    assert dynamic and all("project.dependencies" in g["detail"] and g["remedy"] for g in dynamic)
    directive = [g for g in record["gaps"] if g["path"] == "legacy/setup.cfg"]
    assert directive and all(g["kind"] == "manifest_partial" and "requirements.txt" in g["detail"] for g in directive)


def test_unknown_setup_name_or_computed_package_dir_has_a_remedy(tmp_path):
    record = _scan(tmp_path, {"setup.py": 'name = "unrelated"\nsetup(name=read_name(), package_dir=compute())\n'})
    [unit] = record["units"]
    assert unit.get("name") is None and "source_roots" not in unit
    why = [g for g in record["gaps"] if g["kind"] == "not_executed" and g["path"] == "setup.py"]
    assert any(g.get("unit") == "." for g in why)
    assert all(g["cause"] and g["remedy"] for g in why)
    assert any("literal package name" in g["detail"] for g in why)
    assert any("tool.setuptools.package-dir" in g["remedy"] for g in why)


def test_pep508_validates_the_whole_item_and_keeps_good_siblings_and_poetry_tables(tmp_path):
    record = _scan(tmp_path, {
        "pyproject.toml": """[project]
name = "app"
dependencies = [
  "thing[extra] (>=1, <2) ; python_version >= '3.10'",
  "broken trailing words",
  "archive @ git+https://user:token@repo.example:8443/lib#tag",
]
[dependency-groups]
dev = [{include-group = "test"}]
test = ["other==1"]
[tool.poetry.dependencies]
python = "^3.10"
lib = {version = "^2.1", extras = ["cli"]}
""",
        "legacy/setup.cfg": "[metadata]\nname = legacy\n[options]\ninstall_requires =\n"
                            "    malformed @\n    valid == 1  # comment\n[options.extras_require]\n"
                            "dev = tool[extra]~=2.0\n",
    })
    packages = {p["name"]: p.get("version") for p in record["packages"] if p["ecosystem"] == "pypi"}
    assert packages == {"thing": "<2,>=1", "archive": None, "other": "==1", "lib": "^2.1",
                        "valid": "==1", "tool": "~=2.0"}
    assert {g["path"] for g in record["gaps"] if "PEP 508" in g["detail"]} == {"pyproject.toml", "legacy/setup.cfg"}
    assert next(u for u in record["units"] if u["root"] == ".")["registries"] == ["https://repo.example:8443"]


@pytest.mark.parametrize("files,registries,origins", [
    ({"pyproject.toml": '[[tool.uv.index]]\nname="corp"\nurl="https://corp.example/simple"\nexplicit=true\n'},
     ["https://corp.example"], None),  # an index for the packages that name it, and none does
    ({"pyproject.toml": '[[tool.poetry.source]]\nname="corp"\nurl="https://corp.example/simple"\npriority="explicit"\n'},
     ["https://corp.example"], None),
    ({"pyproject.toml": '[[tool.pdm.source]]\nname="corp"\nurl="https://corp.example/simple"\n'},
     ["https://corp.example"], {".": {"*": "https://corp.example"}}),
    ({"app/pyproject.toml": '[project]\nname="app"\n[tool.uv.sources]\nour-lib={index="corp"}\n', "pyproject.toml":
      '[tool.uv.workspace]\nmembers=["app"]\n[[tool.uv.index]]\nname="corp"\nurl="https://corp.example"\nexplicit=true\n'},
     ["https://corp.example"], {"app": {"our-lib": "https://corp.example"}}),  # a member names its workspace's index
    ({"pyproject.toml": '[tool.uv]\nfind-links=["./wheels"]\n[tool.uv.sources]\nnear={path="near"}\n'},
     None, {".": {"*": "file:", "near": "file:"}}),
    ({"requirements.txt": "--no-index\n--find-links ./wheels\nour-lib==1.9\n"}, None, {"requirements.txt": {"*": "file:"}}),
    ({"requirements.txt": "git+https://git.example/a.git\nb @ git+https://git.example/b.git\n"},
     ["https://git.example"], {".": {"b": "https://git.example"}, "requirements.txt": {"b": "https://git.example"}}),
    ({"requirements.in": "our-lib\n", "requirements.txt": "# This file is autogenerated by pip-compile with Python 3.12\n"
      "# by the following command:\n#\n#    pip-compile requirements.in\n#\n--index-url https://corp.example/simple\n\n"
      "our-lib==1.9\n    # via -r requirements.in\n"}, ["https://corp.example"], {
          "requirements.txt": {"*": "https://corp.example"}, "requirements.in": {"*": "https://corp.example"}}),
    ({"requirements.txt": "-c limits/all.txt\nour-lib\n", "limits/all.txt": "--extra-index-url https://corp.example\n"},
     ["https://corp.example"], {"requirements.txt": {"*": "https://corp.example"}}),  # pip reads the options there too
], ids=["uv explicit", "poetry explicit", "pdm", "uv member", "uv local", "pip local", "bare URL", "pip-compile",
        "constraints"])
def test_an_index_gives_the_packages_the_tool_takes_from_it(tmp_path, files, registries, origins):
    record = _scan(tmp_path, files)
    assert record["units"][-1].get("registries") == registries
    assert {row["path"]: row["origins"] for row in record.get("package_origins", ())} == (origins or {})


@pytest.mark.parametrize("lockfile,source", [
    ("poetry.lock", '[package.source]\ntype = "legacy"\nurl = "https://corp.example/simple"\n'),
    ("uv.lock", 'source = { registry = "https://corp.example/simple" }\n')])
@pytest.mark.parametrize("manifest", [{}, {"svc/pyproject.toml": "[project]\n{% if service.database %}\n"}], ids=["none", "template"])
def test_a_lockfile_says_where_its_packages_come_from_without_a_readable_manifest(tmp_path, manifest, lockfile, source):
    record = _scan(tmp_path, {**manifest, f"svc/{lockfile}": f'version = 1\n[[package]]\nname = "our-lib"\nversion = "1.9"\n{source}'})
    assert {row["path"]: row["origins"]["our-lib"] for row in record["package_origins"]} == {"svc": "https://corp.example"}


@pytest.mark.parametrize(("manifest", "text"), [
    ("pyproject.toml", '[project]\nname="app"\ndependencies=["my-lib @ https://repo.example/lib.whl"]'),
    ("pyproject.toml", '[tool.poetry]\nname="app"\n[tool.poetry.dependencies]\n'
                       'my-lib = {git="https://repo.example/lib.git"}'),
    ("pyproject.toml", '[tool.poetry]\nname="app"\n[tool.poetry.group.dev.dependencies]\n'
                       'my-lib = [{url="https://repo.example/lib.whl", python=">=3.10"}]'),
    ("setup.cfg", "[metadata]\nname=app\n[options.extras_require]\n"
                  "dev = my-lib @ git+https://repo.example/lib.git#subdirectory=pkg"),
    ("setup.py", 'req = ["my-lib @ git+https://repo.example/lib.git"]\n'
                 'setup(name="app", install_requires=req, package_dir=compute())'),
    ("setup.py", 'setup(name="app", extras_require={"dev": ("my-lib @ https://repo.example/lib.whl",)})'),
])
def test_direct_reference_is_external_even_with_a_local_distribution_of_that_name(tmp_path, manifest, text):
    record = _scan(tmp_path, {manifest: text, "lib/pyproject.toml": '[project]\nname="my_lib"\n'})
    units = {u["name"]: u for u in record["units"]}
    assert "my_lib" in units and units["app"]["depends_on"] == []
    assert units["app"]["registries"] == ["https://repo.example"]
    assert [(row["path"], row["origins"]) for row in record["package_origins"]] == [
        (units["app"]["root"], {"my-lib": "https://repo.example"})]
    assert [(p["ecosystem"], p["name"]) for p in record["packages"]] == [("pypi", "my-lib")]


def test_conditional_poetry_sources_keep_both_the_local_edge_and_the_remote_package(tmp_path):
    record = _scan(tmp_path, {
        "pyproject.toml": '[tool.poetry]\nname="app"\n[tool.poetry.dependencies]\n'
                          'lib = [{path="lib", python="<3.12"}, {git="https://repo.example/lib", python=">=3.12"}]',
        "lib/pyproject.toml": '[project]\nname="lib"\n'})
    assert next(u for u in record["units"] if u["name"] == "app")["depends_on"] == ["lib"]
    assert [(p["ecosystem"], p["name"]) for p in record["packages"]] == [("pypi", "lib")]


def test_setup_multiline_requirements_keep_local_edges_remote_urls_and_versions(tmp_path):
    source = '''setup(name="app", install_requires="""
        # Dependencies for the CLI
        local
        click>=8  # required at runtime
        my-lib @ git+https://repo.example/lib.git#subdirectory=pkg
    """, extras_require={"dev": ["""pytest>=8
        coverage==7.6
    """], "docs": "sphinx\\nfuro"})
    '''
    record = _scan(tmp_path, {
        "setup.py": source,
        "lib/pyproject.toml": '[project]\nname="my_lib"\n',
        "local/pyproject.toml": '[project]\nname="local"\n'})
    app = next(u for u in record["units"] if u["name"] == "app")
    assert app["depends_on"] == ["local"] and app["registries"] == ["https://repo.example"]
    packages = {p["name"]: p.get("version") for p in record["packages"] if p["ecosystem"] == "pypi"}
    assert packages == {"click": ">=8", "my-lib": None, "pytest": ">=8", "coverage": "==7.6",
                        "sphinx": None, "furo": None}
    assert not any(g["kind"] == "manifest_unreadable" for g in record["gaps"])
    assert premap.requirements.vcs_requirements("setup.py", source) == [
        ("my-lib", "https://repo.example/lib.git#subdirectory=pkg")]


def test_setup_requirements_join_continuations_in_every_requirement_keyword():
    source = r'''setup(name="app", install_requires=r"""
        click>=8, \
            <9
        rich
    """, setup_requires="""
        wheel
        tool @ git+https://repo.example/tool.git
    """)
    '''
    (_, lines), = python_manifests.setup_groups(python_manifests.setup_keywords(source))
    click, rich = map(python_manifests.requirement, lines)
    assert click.name == "click" and {str(part) for part in click.specifier} == {">=8", "<9"} and rich.name == "rich"
    assert premap.requirements.vcs_requirements("setup.py", source) == [("tool", "https://repo.example/tool.git")]


def test_setup_literal_requirements_link_normally_and_computed_extras_have_a_remedy(tmp_path):
    record = _scan(tmp_path, {
        "setup.py": 'setup(name="app", install_requires=["my-lib", "click>=8"], extras_require=read_extras())',
        "lib/pyproject.toml": '[project]\nname="my_lib"\n'})
    assert next(u for u in record["units"] if u["name"] == "app")["depends_on"] == ["my_lib"]
    assert any(p["name"] == "click" and p["version"] == ">=8" for p in record["packages"])
    assert any(g.get("cause") == "computed requirements" and g["remedy"] for g in record["gaps"])


def test_a_marker_does_not_declare_a_host_and_other_manifests_keep_names_intact():
    assert origins.requirement('tool; platform_version == "https://not-a-source.example/path"') is None
    assert origins.origin("git+ssh://git@host.example/tool.git") == "ssh://host.example"
    assert origins.origin("git@host.example:acme/tool.git") == "ssh://host.example"
    assert origins.origin("https://user:password@[::1]:8443/path") == "https://[::1]:8443"
    assert build_units._names(["@org/api", "prefix:name", "suffix!", "prefix:name"]) == [
        "@org/api", "prefix:name", "suffix!"]


def test_a_url_that_pip_names_is_a_package_of_its_origin_and_its_ref_is_no_version(tmp_path):
    """pip names a URL without `name @` by its `egg` fragment, editable or not, and a wheel's by its file (PEP 427)."""
    record = _scan(tmp_path, {
        "pyproject.toml": "[project]\nname = 'shop'\nversion = '1'\n",
        "requirements-test.txt": (
            "git+https://user:token@git.example.com/shop/widget.git@main#egg=widget\n"
            "-e git+ssh://git@git.example.com/shop/gizmo.git@v2#egg=Gizmo[all]&subdirectory=py\n"
            "https://files.example.com/bolt-1.2.tar.gz#egg=bolt ; sys_platform == 'linux'\n"
            "https://files.example.com/nut-3.4-py3-none-any.whl\n"
            "gear @ git+https://git.example.com/shop/gear.git@main\n"
            "cog @ file:///srv/cog-1.0-py3-none-any.whl\n"
            # names no package: no egg, a path, a repository of this machine
            "git+https://git.example.com/shop/unnamed.git@main\n"
            "./libs/local#egg=local\n-e ../shared#egg=shared\ngit+file:///srv/repo#egg=repo\n")})
    assert [(p["name"], p["declared_in"], p.get("version"), p.get("marker")) for p in record["packages"]] == [
        ("widget", "requirements-test.txt#L1", None, None), ("gizmo", "requirements-test.txt#L2", None, None),
        ("bolt", "requirements-test.txt#L3", None, 'sys_platform == "linux"'),
        ("nut", "requirements-test.txt#L4", "==3.4", None), ("gear", "requirements-test.txt#L5", None, None),
        ("cog", "requirements-test.txt#L6", None, None)]
    [stated] = [row["origins"] for row in record["package_origins"] if row["path"] == "requirements-test.txt"]
    assert {name: stated[name] for name in ("widget", "gizmo", "bolt", "nut", "gear", "cog")} == {
        "widget": "https://git.example.com", "gizmo": "ssh://git.example.com", "bolt": "https://files.example.com",
        "nut": "https://files.example.com", "gear": "https://git.example.com", "cog": "file:"}


def test_the_requirements_of_a_dot_folder_are_declared_in_their_own_file_for_the_project_that_holds_it(tmp_path):
    """The shop keeps the requirements of its build and of its tests in `.ops/`, which no criterion names. Each file Git
    tracks there keeps its own lines: a library the shop also asks for elsewhere stays two requests, a file another one
    includes is read once, and a constraint is in no unit (no command says that it only limits: its lines are requests).
    What Git does not track there is not the shop's, as what Git ignores elsewhere is not, also when a tracked file
    includes it: the include is a gap."""
    project = tmp_path / "project"
    for rel, text in {
            "pyproject.toml": "[project]\nname = 'shop'\nversion = '1'\n"
                              "[project.optional-dependencies]\nnotebook = ['widgets>=6']\n",
            ".ops/requirements-build.txt": "maker>=0.1\nuploader\n",
            ".ops/requirements-test.txt": "-r requirements-common.txt\n-c requirements-limits.txt\n-r local.in\n"
                                          "checker ; python_version < '3.13'\n"
                                          "git+https://git.example.com/shop/notes.git@main#egg=notes\nwidgets\n",
            ".ops/requirements-common.txt": "-r requirements-test.txt\ncommon\n",
            ".ops/requirements-limits.txt": "widgets<9\nnever-installed==1\n"}.items():
        (project / rel).parent.mkdir(parents=True, exist_ok=True)
        (project / rel).write_text(text, encoding="utf-8")
    for argv in (["init", "-q"], ["add", "-A"]):
        subprocess.run(["git", *argv], cwd=project, check=True, timeout=60)
    record = _scan(tmp_path, {".ops/local.in": "beside\n", ".ops/requirements-mine.in": "mine\n",
                              ".gitignore": "requirements-own.in\n", "requirements-own.in": "own\n"})
    assert sorted((p["declared_in"], p["name"], p.get("version"), p.get("marker")) for p in record["packages"]) == [
        (".ops/requirements-build.txt#L1", "maker", ">=0.1", None), (".ops/requirements-build.txt#L2", "uploader", None, None),
        (".ops/requirements-common.txt#L2", "common", None, None),
        (".ops/requirements-limits.txt#L1", "widgets", "<9", None),
        (".ops/requirements-limits.txt#L2", "never-installed", "==1", None),
        (".ops/requirements-test.txt#L4", "checker", None, 'python_version < "3.13"'),
        (".ops/requirements-test.txt#L5", "notes", None, None), (".ops/requirements-test.txt#L6", "widgets", None, None),
        ("pyproject.toml#L5", "widgets", ">=6", None)]
    [unit] = record["units"]
    assert (unit["root"], unit["manifest"], unit["config"]["requirements"]) == (".", "pyproject.toml", [
        ".ops/requirements-build.txt", ".ops/requirements-common.txt", ".ops/requirements-test.txt"])
    assert [(gap["path"], gap["cause"]) for gap in record["gaps"] if gap["kind"] == "manifest_partial"] == [
        (".ops/requirements-test.txt", "include not read")]


def _asked(record):
    """What step 9 takes as a request: `(name, version, file, where its version is)`."""
    from daodan.security.inventory import inventory
    return [(name, site.get("version", version), site["path"], site.get("version_from"))
            for _, name, version, site in inventory({}, record, {}, {})]


def test_a_constraint_limits_a_version_and_neither_installs_nor_asks_for_it(tmp_path):
    """pip's `-c` gives the version to take of what something else installs. The image of the shop installs `base.txt`:
    flask has the version of the constraint, which is where its request says. The lines of the constraint stay in the
    map as a catalog's do, no unit installs them and step 9 does not take them as requests. A file that is also
    included with `-r` is installed. A page about the image is no image whose commands are in doubt."""
    record = _scan(tmp_path, {
        "pyproject.toml": "[project]\nname = 'shop'\nversion = '1'\n",
        "Dockerfile.md": "# The image\n\nIt holds the libraries of the shop.\n",
        "Dockerfile": "FROM python:3.13\nCOPY . .\nRUN pip install --no-cache-dir -r requirements/base.txt\n",
        "requirements/base.txt": "-c constraints.txt\n-c shared.txt\n-r shared.txt\nflask\n",
        "requirements/shared.txt": "attrs>=23\n", "requirements/constraints.txt": "flask==3.0.0\nunused==1.0\n"})
    assert [(p["name"], p["declared_in"], p.get("version"), p.get("catalog")) for p in record["packages"]] == [
        ("flask", "requirements/base.txt#L4", "==3.0.0", None),
        ("flask", "requirements/constraints.txt#L1", "==3.0.0", "constraints"),
        ("unused", "requirements/constraints.txt#L2", "==1.0", "constraints"),
        ("attrs", "requirements/shared.txt#L1", ">=23", None)]
    [unit] = record["units"]
    assert unit["config"]["requirements"] == ["requirements/base.txt", "requirements/shared.txt"]
    assert _asked(record) == [("flask", "==3.0.0", "requirements/base.txt", "requirements/constraints.txt#L1"),
                              ("attrs", ">=23", "requirements/shared.txt", None)]


BASE = "install:\n\tpip install -r requirements/base.txt\n"


@pytest.mark.parametrize("files,installed", [
    ({"Dockerfile": "FROM python:3.13\nCOPY . .\nRUN pip install -r requirements/prod.txt\n"}, True),
    ({".github/workflows/ci.yml": "jobs:\n  test:\n    steps:\n      - run: pip install -r requirements/prod.txt\n"}, True),
    ({"tox.ini": "[testenv]\ndeps = -r requirements/prod.txt\ncommands = pytest\n"}, True),
    ({"Makefile": "install:\n\t$(PIP) install -r requirements/prod.txt\n"}, True),
    ({}, False),
    ({"Makefile": BASE + "extra:\n\tpip install -r requirements/$(WHICH).txt\n"}, False),
    ({"Makefile": BASE, "Dockerfile": "FROM python:3.13\nRUN <<EOF\npip install -r requirements/$LIST.txt\nEOF\n"}, False),
    ({"Makefile": BASE, "tox.ini": "[testenv]\ndeps = -r{toxinidir}/requirements/{envname}.txt\n"}, False),
    ({"Makefile": BASE, "setup.sh": "if true; then\n  pip install -r requirements/base.txt\n"}, False),
    ({"Makefile": BASE, "README.md": "On the server, `pip install -r requirements/prod.txt`.\n"}, False),
    ({"Makefile": BASE, "noxfile.py": "def test(session):\n    session.install('-r', 'requirements/prod.txt')\n"}, False),
], ids=["image", "pipeline", "tox", "make", "no command", "a name in a variable", "a variable of an image",
        "a name that tox computes", "a script that bash refuses", "named in prose", "named in code"])
def test_a_list_that_limits_another_one_stays_asked_for_where_something_may_install_it(tmp_path, files, installed):
    """The documentation of the shop stays within the versions of its production list: `-c prod.txt` says that, and not
    that nobody installs `prod.txt`. Its packages are requests, unless the commands of the shop show that it only
    limits. The unit has it where a command installs it."""
    record = _scan(tmp_path, {"app.py": "import flask\n", "requirements/base.txt": "-c prod.txt\nflask\n",
                              "requirements/prod.txt": "flask==3.0.0\nwerkzeug==3.0.1\n", **files})
    assert not [p for p in record["packages"] if p.get("catalog")]
    assert ("werkzeug", "==3.0.1", "requirements/prod.txt", None) in _asked(record)
    assert ("requirements/prod.txt" in record["units"][0]["config"]["requirements"]) is installed


@pytest.mark.parametrize("command", ["    pip-compile requirements/{}.in", None, "    make requirements"],
                         ids=["header", "--no-header", "CUSTOM_COMPILE_COMMAND"])
def test_a_layer_that_pip_compile_wrote_is_installed_whatever_its_header_says(tmp_path, command):
    """The layers of pip-tools' documentation: `dev.in` takes `base.txt`, the lock of production, as its limit. What
    the header of a lock says can be off or the project's own."""
    def header(layer):
        return "" if command is None else (
            f"#\n# This file is autogenerated by pip-compile with Python 3.13\n# by the following command:\n#\n"
            f"#{command.format(layer)}\n#\n")
    record = _scan(tmp_path, {
        "requirements/base.in": "flask\n", "requirements/base.txt": f"{header('base')}flask==3.0.0\nwerkzeug==3.0.1\n",
        "requirements/dev.in": "-c base.txt\npytest\n", "requirements/dev.txt": f"{header('dev')}pytest==9.0.2\n",
        "Makefile": "dev:\n\tpip install -r requirements/dev.in\n"})
    assert ("werkzeug", "==3.0.1", "requirements/base.txt", None) in _asked(record)
    [unit] = record["units"]
    assert unit["config"]["requirements"] == [f"requirements/{name}" for name in ("base.in", "base.txt", "dev.in", "dev.txt")]


@pytest.mark.parametrize("folder", ["", "requirements/"])
def test_a_request_has_the_versions_of_every_line_that_limits_it_in_its_run(tmp_path, folder):
    """The example of pip's documentation, a list with `-r other-requirements.txt` and `-c constraints.txt`. pip takes
    every line of the constraint, and a line with a condition only where it holds. A request with versions of its own
    keeps them. Each line of the constraint is a limit, none a request (`constraints.txt` is a requirements file only in
    a folder of them)."""
    record = _scan(tmp_path, {
        "app.py": "import django\n", "Makefile": f"install:\n\tpip install -r {folder}requirements.txt\n",
        f"{folder}requirements.txt": "pytest\nkeyring >= 4.1.1\nbeautifulsoup4\nidna ; python_version < '3.14'\n"
                                     "-r other-requirements.txt\n-c constraints.txt\n",
        f"{folder}other-requirements.txt": "django\n",
        f"{folder}constraints.txt": "django>=4,<5\ndjango!=4.2.0\nkeyring<26\nidna==3.7 ; python_version >= '3.9'\n"
                                    "beautifulsoup4==4.12.2 ; python_version < '3.13'\n"
                                    "beautifulsoup4==4.13.1 ; python_version >= '3.13'\n"})
    place = f"{folder}constraints.txt#L"
    assert {(p["name"], p.get("marker"), p.get("version"), p.get("version_from")) for p in record["packages"]
            if not p.get("catalog")} == {
        ("pytest", None, None, None), ("keyring", None, ">=4.1.1", None), ("beautifulsoup4", None, None, None),
        ("beautifulsoup4", 'python_version < "3.13"', "==4.12.2", f"{place}5"),
        ("beautifulsoup4", 'python_version >= "3.13"', "==4.13.1", f"{place}6"),
        ("idna", 'python_version < "3.14"', None, None),
        ("idna", '(python_version < "3.14") and (python_version >= "3.9")', "==3.7", f"{place}4"),
        ("django", None, "!=4.2.0,<5,>=4", f"{place}1")}
    assert [(p["declared_in"], p["version"]) for p in record["packages"] if p.get("catalog")] == ([
        (f"{place}1", "<5,>=4"), (f"{place}2", "!=4.2.0"), (f"{place}3", "<26"), (f"{place}4", "==3.7"),
        (f"{place}5", "==4.12.2"), (f"{place}6", "==4.13.1")] if folder else [])
    assert not [name for name, _, path, _ in _asked(record) if path == f"{folder}constraints.txt"]


@pytest.mark.parametrize("name", ["requirements.txt", "requirements.in"])
def test_the_requirements_of_a_folder_are_its_own_also_when_its_tests_take_them_as_a_limit(tmp_path, name):
    """`requirements.txt` is the manifest of its folder, and a hosting service installs it by that name with no command
    of the project. That the list of the tests stays within its versions does not make it a list that nobody
    installs."""
    record = _scan(tmp_path, {"app.py": "import flask\n", name: "flask==3.0.0\n",
                              "requirements-dev.txt": f"-c {name}\npytest\n",
                              "Makefile": "test:\n\tpip install -r requirements-dev.txt\n"})
    [unit] = record["units"]
    assert (unit["manifest"], unit["config"]["requirements"]) == (name, sorted(["requirements-dev.txt", name]))
    assert [(p["name"], p.get("version"), p.get("catalog")) for p in record["packages"]] == [
        ("pytest", None, None), ("flask", "==3.0.0", None)]


def test_an_invalid_pip_requirement_has_a_line_and_action(tmp_path):
    record = _scan(tmp_path, {"requirements.txt": "requests>=2\ninvalid >>> 2\n"})
    assert [(p["name"], p["version"]) for p in record["packages"]] == [("requests", ">=2")]
    assert any(g["kind"] == "manifest_unreadable" and "line 2" in g["detail"] and g["cause"] and "Correct" in g["remedy"]
               for g in record["gaps"])


@pytest.mark.parametrize("encoding", ["utf-8", "utf-8-sig", "utf-16", "utf-16-be"])
@pytest.mark.parametrize("name", ["requirements.txt", "requirements.in"])
def test_a_requirements_file_is_read_by_its_byte_order_mark_as_pip_reads_it(tmp_path, name, encoding):
    """`pip freeze > requirements.txt` writes UTF-16 in Windows PowerShell 5."""
    project = tmp_path / "project"
    project.mkdir()
    mark = "\ufeff" if encoding == "utf-16-be" else ""  # the other names write their own
    (project / name).write_bytes(f"{mark}flask==3.0.0\r\nrequests>=2\r\n".encode(encoding))
    record = _scan(tmp_path, {})
    assert [(p["name"], p["version"], p["declared_in"]) for p in record["packages"]] == [
        ("flask", "==3.0.0", f"{name}#L1"), ("requests", ">=2", f"{name}#L2")]
    assert not [gap for gap in record["gaps"] if gap["kind"] == "manifest_unreadable"]


def test_a_utf_16_file_cut_in_a_character_gives_the_lines_it_has(tmp_path):
    (tmp_path / "project").mkdir()
    (tmp_path / "project/requirements.txt").write_bytes("flask==3.0.0\nrequests>=2\n".encode("utf-16")[:-1])
    assert [(p["name"], p["version"]) for p in _scan(tmp_path, {})["packages"]][0] == ("flask", "==3.0.0")


def test_a_computed_make_test_argument_is_a_gap(tmp_path):
    record = _scan(tmp_path, {"Makefile": "check:\n\tpython -m unittest discover -s $(TESTS)\n"})
    assert not record.get("tests")
    assert any("Supply literal arguments" in g["detail"] for g in record["gaps"])


def test_a_locked_workspace_waits_for_uv_and_preserves_declarations(tmp_path):
    files = {
        "pyproject.toml": '[tool.uv.workspace]\nmembers = ["libs/*"]\nexclude = ["libs/independent"]\n',
        "uv.lock": "version = 1\n",
        "libs/app/pyproject.toml": '[project]\nname = "app"\ndependencies = ["core", "requests>=2"]\n'
                                  '[tool.uv.sources]\ncore = {workspace=true}\n',
        "libs/core/pyproject.toml": '[project]\nname = "core"\n',
        "libs/independent/pyproject.toml": '[project]\nname = "independent"\n',
    }
    fast = _scan(tmp_path / "fast", files)
    assert [u["name"] for u in fast["units"]] == ["independent"]
    assert not fast.get("workspace")
    assert any(g["kind"] == "model_not_run" and g["source"].startswith("uv@") for g in fast["gaps"])
    assert {g["path"] for g in fast["gaps"] if g["kind"] == "model_unit_missing"} == {
        "pyproject.toml", "libs/app/pyproject.toml", "libs/core/pyproject.toml"}
    assert any(p["name"] == "requests" and p["version"] == ">=2" for p in fast["packages"])

    def uv(commands):
        export = ('[[packages]]\nname = "app"\ndirectory = {path = "libs/app"}\n'
                  '[[packages]]\nname = "core"\ndirectory = {path = "libs/core"}\n')
        tree = "app v1\n└── core v1\ncore v1\n"
        return [{"returncode": 0, "stdout": export if command["argv"][1] == "export" else tree, "stderr": ""}
                for command in commands]

    full = _scan(tmp_path / "full", files, uv)
    units = {u["name"]: u for u in full["units"]}
    assert units["app"]["depends_on"] == ["core"]
    assert units["app"]["sources"] == [premap.label(premap.uv)]
    assert full["workspace"][0]["members"] == ["libs/app", "libs/core"]
    assert [p["name"] for p in full["packages"]] == ["requests"]


def test_uv_missing_unit_names_the_manifest_and_recovery(tmp_path):
    def missing(commands):
        return [{"returncode": 0, "stdout": "", "stderr": ""} for _ in commands]

    record = _scan(tmp_path, {"uv.lock": "version = 1\n", "pyproject.toml": '[project]\nname = "app"\n'}, missing)
    assert not record["units"]
    assert any(g["kind"] == "model_failed" and g["path"] == "pyproject.toml" and g["cause"] and "refresh uv.lock" in g["remedy"]
               for g in record["gaps"])


def test_pip_compile_is_recognized_only_in_a_header_comment():
    assert premap.requirements._parse("#    pip-compile requirements.in\nrequests==2\n")["compiled"] == ["requirements.in"]
    assert premap.requirements._parse("requests==2  # pip-compile unrelated.in\n")["compiled"] == []


@pytest.mark.parametrize("command,names", [
    # pip-compile 7.7 writes each option as one word and quotes a name when the shell needs it
    ("pip-compile --constraint=limits.in --output-file=app.txt 'my deps/app.in'", ["limits.in", "my deps/app.in"]),
    ("pip-compile 'deps\\app.in'", ["deps/app.in"]), ("uv pip compile deps\\app.in -c limits.in", ["deps/app.in", "limits.in"]),
    ("pip-compile app.in, don't edit", []), ("make app.in", [])])
def test_the_header_of_a_compiled_file_names_its_sources_as_the_tool_writes_them(command, names):
    assert premap.requirements._parse(f"#    {command}\nrequests==2\n")["compiled"] == names


@pytest.mark.parametrize("source,path", [("../../lib", "../../requirements/api.in"), ("./lib", "requirements/api.in")],
                         ids=["from the service", "from the root"])
def test_a_lock_compiled_from_a_file_of_another_folder_stays_with_its_own_service(tmp_path, source, path):
    record = _scan(tmp_path, {
        "requirements/api.in": f"-e {source}\n", "requirements/dev.txt": "attrs\n",
        "services/api/requirements.txt": f"#    uv pip compile {path}\n-e {source}\n",
        "lib/setup.py": "from setuptools import setup\nsetup(name='lib')\n"})
    units = {unit["root"]: unit.get("depends_on") or [] for unit in record["units"]}
    assert (units.keys(), units["services/api"]) == ({".", "services/api", "lib"}, ["lib"])
    assert not [gap for gap in record["gaps"] if gap.get("cause") == "missing local project"]


@pytest.mark.parametrize("folder", ["deps", "requirements"])
@pytest.mark.parametrize("tool", ["uv pip compile", "pip-compile"])
@pytest.mark.parametrize("lock,dev", [("requirements.txt", "requirements-dev.txt"),
                                      ("api/requirements.txt", "api-dev/requirements.txt")], ids=["one unit", "two units"])
def test_a_lock_that_another_one_takes_as_a_constraint_stays_in_its_unit(tmp_path, folder, tool, lock, dev):
    """pip-tools' layered workflow. The `.in` files stand in a folder of their own, which is no unit."""
    record = _scan(tmp_path, {
        f"{folder}/README.md": "x\n", f"{folder}/app.in": "attrs\n", f"{folder}/dev.in": f"-c ../{lock}\npytest\n",
        lock: f"#    {tool} {folder}/app.in\nattrs==26.1.0\n", dev: f"#    {tool} {folder}/dev.in\npytest==9.0.2\n"})
    units = {unit["root"]: (unit["manifest"], {rel for rel in unit["config"]["requirements"] if rel.endswith(".txt")})
             for unit in record["units"]}
    if folder == "requirements" and units.keys() != {"."}:
        units.pop(".")  # the folder's own files are the root's
    assert units == ({".": (lock, {lock, dev})} if "/" not in lock else {
        "api": (lock, {lock}), "api-dev": (dev, {dev})})


@pytest.mark.parametrize("header,body,kinds", [
    ("uv pip compile requirements.in -c https://a-token@git.example/limits.in", "", ["manifest_partial"]),
    ("pip-compile /home/someone/app/old.in", "-e file:///home/someone/app/lib\n", ["manifest_partial"]),
    ("pip-compile /home/someone/app/requirements.in", "-e file:///home/someone/app/lib\n", []),
    ("pip-compile 'C:\\Users\\someone\\app\\requirements.in'", "", []),
], ids=["URL", "absolute and missing", "absolute", "Windows"])
def test_no_gap_repeats_a_token_or_a_path_that_a_compile_command_wrote(tmp_path, header, body, kinds):
    record = _scan(tmp_path, {"requirements.in": "attrs\n", "requirements.txt": f"#    {header}\n{body}attrs==26.1.0\n"})
    assert [gap["kind"] for gap in record["gaps"]] == kinds
    assert not [word for word in ("a-token", "someone") if word in str(record)]


@pytest.mark.parametrize("line", [
    "index-url = https://ann:a-token@pypi.example/simple", "widget = https://ann:a-token@files.example/widget.zip",
    "widget: https://ann:a-token@files.example/widget.zip", "widget https://ann:a-token@files.example/widget.zip",
    "./https://ann:a-token@files.example/widget.zip", "-e widget=https://ann:a-token@git.example/widget.git",
    "git://ann:a-token@git.example/widget.git#egg=widget", "s3://ann:a-token@files.example/widget.zip#egg=widget",
    "git+git@git.example:a-token/widget.git#egg=widget", "-e git@git.example:a-token/widget.git#egg=widget",
], ids=["pip.conf", "equals", "colon", "space", "a path and an address", "editable", "Git without -e", "scheme",
        "Git's own form", "Git's own form with -e"])
def test_a_line_with_an_address_that_pip_refuses_is_a_gap_with_its_number_alone(tmp_path, line):
    """pip's parser does not look at the disk, so it takes each of these for a path: pip stops at it."""
    record = _scan(tmp_path, {"requirements.txt": f"attrs==26.1.0\n{line}\n"})
    assert [(gap["kind"], gap["path"], gap["detail"]) for gap in record["gaps"]] == [
        ("manifest_unreadable", "requirements.txt", "pip rejected line 2.")]
    assert [package["name"] for package in record["packages"]] == ["attrs"] and "a-token" not in str(record)


@pytest.mark.parametrize("line,kind", [
    ("api_key = a-token/b1c2", "dependency_unresolved"), ("./a-token", "dependency_unresolved"),
    ("//ann:a-token@files.example/widget", "local_dependency_refused"),
    ("../a-token", "local_dependency_refused"), ("-r widget=https://ann:a-token@files.example/base.txt", "manifest_partial"),
    ("git+file:///srv/a-token/widget.git#egg=widget", "local_dependency_refused"),
    ("git+file://localhost/srv/a-token/widget.git#egg=widget", "local_dependency_refused"),
    ("-e a-token@v1", "dependency_unresolved"),
], ids=["no address", "missing", "no scheme", "outside", "include", "a repository of this machine", "localhost",
        "a folder with an at sign"])
def test_no_gap_repeats_a_line_that_names_nothing_of_the_project(tmp_path, line, kind):
    """Nothing says whether such a line is a path, so the gap gives the file and the line."""
    record = _scan(tmp_path, {"requirements.txt": f"attrs==26.1.0\n{line}\n"})
    [gap] = record["gaps"]
    assert gap["kind"] == kind and "a-token" not in str(record)
    assert kind == "manifest_partial" or "requirements.txt" in (gap["path"], gap.get("file")) and "line 2" in gap["detail"].lower()


def test_an_address_pip_fetches_stays_a_package_of_its_origin(tmp_path):
    """Beside the refused ones: pip reads `-e git://` as `git+git://`."""
    record = _scan(tmp_path, {"requirements.txt": "one @ https://ann:a-token@files.example/one.zip\n"
                              "-e git+https://a-token@git.example/two.git#egg=two\n-e git://git.example/three.git#egg=three\n"})
    assert not record["gaps"] and "a-token" not in str(record)
    assert [package["name"] for package in record["packages"]] == ["one", "two", "three"]
    [stated] = [row["origins"] for row in record["package_origins"] if row["path"] == "requirements.txt"]
    assert stated == {"one": "https://files.example", "two": "https://git.example", "three": "git://git.example"}


def test_a_source_that_only_a_header_names_gives_its_gaps_and_the_projects_that_are_there(tmp_path):
    record = _scan(tmp_path, {
        "requirements.txt": "#    pip-compile deps/app.in requirements/api.in\n-e file:///home/someone/app/lib\nattrs==26.1.0\n",
        "deps/README.md": "x\n", "deps/app.in": "-r https://a-token@git.example/base.in\nattrs ==\n",
        "requirements/api.in": "-e ./missing\n", "requirements/README.md": "x\n"})
    assert sorted((gap["path"], gap["cause"]) for gap in record["gaps"]) == [
        ("deps/app.in", "include not read"), ("deps/app.in", "invalid pip input"),
        ("requirements/api.in", "missing local project")]


def test_a_note_on_how_to_compile_a_file_does_not_make_it_a_compiled_one(tmp_path):
    record = _scan(tmp_path, {"requirements.in": "#    pip-compile requirements.in\n-e /opt/lib\n", "requirements-dev.in": "x\n"})
    assert [unit["manifest"] for unit in record["units"]] == ["requirements.in"]
    assert [gap["kind"] for gap in record["gaps"]] == ["local_dependency_refused"]


@pytest.mark.parametrize("files,unread", [
    ({"deps/app.in": "-e ./lib\n", "deps/README.md": "x\n"}, []), ({}, ["requirements.txt"]),
    ({"deps/app.in": "-e ./lib\n"}, ["requirements.txt"]),
    ({"deps/app.in": "-e ./lib\n", "deps/README.md": "x\n", "requirements.txt":  # the path of the machine that compiled it
      "#    pip-compile deps/app.in\n-e file:///home/someone/app/lib\n"}, []),
    ({"requirements.in": "attrs\n", "requirements.txt": "#    uv pip compile requirements.in deps/app.in\n-e ./lib\n"},
     ["requirements.txt"]),
], ids=["read", "missing", "alone in its folder", "compiled elsewhere", "one of two missing"])
def test_a_compiled_file_keeps_its_local_project_wherever_its_source_stands(tmp_path, files, unread):
    record = _scan(tmp_path, {"requirements.txt": "#    uv pip compile deps/app.in -o requirements.txt\n-e ./lib\n",
                              "lib/setup.py": "from setuptools import setup\nsetup(name='lib')\n", **files})
    assert {unit["root"]: unit.get("depends_on") or [] for unit in record["units"]} == {".": ["lib"], "lib": []}
    assert [gap["path"] for gap in record["gaps"] if gap.get("cause") == "source not read"] == unread
    assert not [gap for gap in record["gaps"] if "/lib" in gap["detail"]]


@pytest.mark.parametrize("lock", ["uv.lock", "poetry.lock"])
def test_a_lock_that_is_a_link_or_cannot_be_read_is_a_gap_without_the_path_of_the_machine(tmp_path, monkeypatch, lock):
    (tmp_path / "project").mkdir()
    (tmp_path / lock).write_text("version = 1\n", encoding="utf-8")
    (tmp_path / "project" / lock).symlink_to(tmp_path / lock)
    files = {"pyproject.toml": '[project]\nname = "app"\n'}
    causes = [[gap["cause"] for gap in _scan(tmp_path, files)["gaps"] if gap["path"] == lock]]

    def refuse(context, rel):
        raise PermissionError(13, "Permission denied", str(context.root / rel))

    monkeypatch.setattr(premap.python_build, "disk_text", refuse)
    record = _scan(tmp_path, files)
    causes.append([gap["cause"] for gap in record["gaps"] if gap["path"] == lock])
    assert causes == [[f"{lock} is a link"], ["PermissionError"]] and str(tmp_path) not in str(record["gaps"])


def test_setup_vcs_sources_must_be_passed_to_setup():
    source = ('docs = "ignored @ git+https://docs.example/ignored"\n'
              'requires = ["tool @ git+https://repo.example/tool"]\n'
              'setup(name="app", install_requires=requires)\n')
    assert premap.requirements.vcs_requirements("setup.py", source) == [("tool", "https://repo.example/tool")]


def test_configuration_and_requirements_augment_only_a_unit_uv_reported(tmp_path):
    files = {"uv.lock": "version = 1\n",
             "pyproject.toml": '[project]\nname = "app"\n[project.scripts]\nentry = "app:start"\n'
                               '[tool.setuptools.package-dir]\n"" = "src"\n',
             "setup.cfg": "[metadata]\nname = legacy\n[options]\ninstall_requires = more==3\n",
             "setup.py": "setup(name='legacy')\n",
             "requirements.txt": "requests>=2\n"}
    fast = _scan(tmp_path / "fast", files)
    assert not fast["units"] and fast["starts"][0]["runner"] == "entry"
    assert {package["name"] for package in fast["packages"]} == {"requests", "more"}

    def uv(commands):
        export = '[[packages]]\nname = "app"\ndirectory = {path = "."}\n'
        return [{"returncode": 0, "stdout": export if command["argv"][1] == "export" else "app v1\n", "stderr": ""}
                for command in commands]

    [unit] = _scan(tmp_path / "full", files, uv)["units"]
    assert unit["name"] == "app" and unit["source_roots"] == ["src"]
    assert unit["config"]["requirements"] == ["requirements.txt"]


def test_a_make_expression_is_not_a_nested_shell_invocation(tmp_path):
    record = _scan(tmp_path, {"Makefile": "show:\n\techo $(python -m unittest)\n"})
    assert not record.get("tests")


def _starts(record) -> dict:
    return {start["runner"]: start for start in record.get("starts", ())}


def test_the_programs_of_setup_cfg_and_a_literal_setup_are_starts_where_setuptools_reads_them(tmp_path):
    """`importlib.metadata` reads them as the `entry_points.txt` setuptools writes: names keep their case, a
    gui_script is on the desktop, a one-line value splits at commas; setup()'s replace setup.cfg's; beside a `[project]`
    with programs of its own none, beside one whose `dynamic` misses a table they fill a gap (setuptools 61 to 68 and
    69 onward differ), under another backend none; a file reference, a computed value and a line without `=` are the
    file's gaps; the file is never run."""
    flag = tmp_path / "executed"
    record = _scan(tmp_path, {
        "cfg/setup.cfg": "[options.entry_points]\nconsole_scripts =\n    CalcF = cfg.f:main\n"
                         "gui_scripts =\n    Viewer = cfg.gui:main\npytest11 =\n    plug = cfg.plug\n",
        "one/setup.cfg": "[options.entry_points]\nconsole_scripts = A = one.a:main, B = one.b:main\n",
        "half/pyproject.toml": '[project]\nname = "half"\nversion = "1"\ndynamic = ["scripts"]\n',
        "half/setup.cfg": "[options.entry_points]\nconsole_scripts =\n    half-cli = half.a:main\n"
                          "gui_scripts =\n    half-gui = half.gui:main\n",
        "both/pyproject.toml": '[project]\nname = "both"\nversion = "1"\ndynamic = ["scripts", "gui-scripts"]\n',
        "both/setup.cfg": "[options.entry_points]\nconsole_scripts =\n    both-cli = both.a:main\n"
                          "gui_scripts =\n    both-gui = both.gui:main\n",
        "dyn/pyproject.toml": '[project]\nname = "dyn"\nversion = "1"\ndynamic = ["gui-scripts"]\n'
                              '[project.scripts]\nShared = "dyn.a:main"\n',
        "dyn/setup.cfg": "[options.entry_points]\nconsole_scripts =\n    Other = dyn.b:main\n"
                         "gui_scripts =\n    Window = dyn.gui:main\n",
        "hatch/pyproject.toml": '[build-system]\nrequires = ["hatchling"]\nbuild-backend = "hatchling.build"\n',
        "hatch/setup.cfg": "[options.entry_points]\nconsole_scripts =\n    stale = hatch.old:main\n",
        "lit/setup.cfg": "[options.entry_points]\nconsole_scripts =\n    cfg-only = lit.c:main\n",
        "eps/pyproject.toml": '[project]\nname = "eps"\nversion = "1"\ndynamic = ["scripts"]\n'
                              '[tool.setuptools.dynamic]\nentry-points = {file = ["eps.txt"]}\n',
        "eps/setup.cfg": "[options.entry_points]\nconsole_scripts =\n    eps-cfg = eps.c:main\n",
        "empty/pyproject.toml": '[project]\nname = "empty"\nversion = "1"\n[project.scripts]\n',
        "empty/setup.cfg": "[options.entry_points]\nconsole_scripts =\n    empty-cfg = empty.c:main\n",
        "plugempty/pyproject.toml": '[project]\nname = "pe"\nversion = "1"\n[project.scripts]\n',
        "plugempty/setup.cfg": "[options.entry_points]\npytest11 =\n    p = pe.p\n",
        "bad/setup.cfg": "[options.entry_points]\nconsole_scripts =\n    bad-cfg = bad.c:main\n",
        "bad/setup.py": "setup(name='bad', entry_points={'console_scripts': ['broken']})\n",
        "lit/setup.py": f"open({str(flag)!r}, 'w')\nsetup(name='lit', entry_points={{\n"
                        "    'console_scripts': ['lit-serve = lit.server:run'],\n"
                        "    'gui_scripts': 'lit = lit.client:main'})\n",
        "ini/setup.py": "setup(name='ini', entry_points='''[gui_scripts]\nini-app = ini:main\n''')\n",
        "file/setup.cfg": "[metadata]\nname = file\n[options]\nentry_points = file: entry_points.cfg\n",
        "calc/setup.py": "setup(name='calc', entry_points=read_entry_points())\n",
        "typo/setup.cfg": "[options.entry_points]\nconsole_scripts =\n    mytool\n"})
    starts = _starts(record)
    assert not flag.exists()
    assert starts["CalcF"]["declared_in"] == "cfg/setup.cfg#options.entry_points.scripts.CalcF"
    assert "surface" not in starts["CalcF"] and starts["Viewer"]["surface"] == "desktop"
    assert "Other" not in starts and "Window" not in starts and "Shared" in starts  # [project]'s own programs win
    assert starts["A"]["declared_in"] == "one/setup.cfg#options.entry_points.scripts.A" and "B" in starts
    assert "half-cli" not in starts and "half-gui" not in starts
    assert "both-cli" in starts and starts["both-gui"]["surface"] == "desktop"
    assert "cfg-only" not in starts and "bad-cfg" not in starts  # setup()'s replace setup.cfg's, even unreadable
    assert "eps-cfg" not in starts and "empty-cfg" not in starts  # replaced by a file's; an empty table, a gap
    assert "stale" not in starts and "plug" not in starts  # another backend's leftover; a plugin's group
    assert starts["lit"] == {"root": "lit", "mode": "run", "runner": "lit", "argv": ["lit"], "surface": "desktop",
                             "declared_in": "lit/setup.py#setup.entry_points.gui-scripts.lit", "port": None,
                             "needs_build": False, "sources": [premap.label(premap.python_build)]}
    assert starts["lit-serve"]["root"] == "lit" and starts["ini-app"]["surface"] == "desktop"
    units = {unit["root"]: unit for unit in record["units"]}
    assert units["cfg"]["config"]["entry_points"] == {"scripts": {"CalcF": "cfg.f:main"},
                                                      "gui-scripts": {"Viewer": "cfg.gui:main"}}
    unread = {gap["path"]: gap["detail"] for gap in record["gaps"] if gap.get("cause") == "entry points not read"}
    assert set(unread) == {"file/setup.cfg", "calc/setup.py", "half/setup.cfg", "eps/pyproject.toml", "empty/setup.cfg"}
    assert "gui-scripts" in unread["half/setup.cfg"] and "69" in unread["half/setup.cfg"]
    assert "tool.setuptools.dynamic" in unread["eps/pyproject.toml"] and "69" in unread["empty/setup.cfg"]
    assert "a file it points to" in unread["file/setup.cfg"] and "computed" in unread["calc/setup.py"]
    [typo] = [gap for gap in record["gaps"] if gap["path"] == "typo/setup.cfg"]
    assert typo["kind"] == "manifest_unreadable" and "pyproject.toml" not in typo["path"]


def test_an_entry_of_a_program_cites_the_file_that_declares_it(tmp_path):
    from types import SimpleNamespace

    from daodan.core.entry_points import flow_entries
    record = _scan(tmp_path, {"setup.cfg": "[options.entry_points]\nconsole_scripts =\n    calc = calc.cli:main\n",
                              "pyproject.toml": '[tool.poetry.scripts]\npo = "calc.po:main"\n'})
    store = SimpleNamespace(format="json", get_file=lambda _path: None)
    rows = {row["label"]: row["declared_in"] for row in flow_entries.declarations(record["units"], store)}
    assert rows == {"calc": "setup.cfg#options.entry_points.scripts.calc", "po": "pyproject.toml#tool.poetry.scripts.po"}

