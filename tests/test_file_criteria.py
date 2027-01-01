"""The one register of the files step 1 collects (`daodan/formats/data/file-criteria.json`): it holds what its consumers
declare, each criterion once, and loses nothing the lists before it collected.

    python -B -m pytest -q -p no:cacheprovider tests/test_file_criteria.py
"""
import ast
import importlib
import json
import os
from pathlib import Path, PurePosixPath
import subprocess

import pytest

from daodan.core import file_criteria, file_inventory, stack_analyser, tree_scope
from daodan.core.snapshot_store import open_snapshot
from daodan.core.source_files import is_inventory_path, MAX_FILE_BYTES
from daodan.formats import catalog, criteria, register

ROOT = Path(__file__).resolve().parents[1]
HELD = json.loads(register.CRITERIA_PATH.read_text(encoding="utf-8"))


def collected(path: str) -> bool:
    return is_inventory_path(PurePosixPath(path))


# ---------------------------------------------------------------- the register and its consumers

def test_the_register_is_what_the_modules_and_the_shipped_scanner_ask_for():
    """A module that changes the files it needs, without `daodan formats criteria`, fails here. The scanner's part is
    compared with the release itself by the Stack Analyzer workflow."""
    assert criteria.check(HELD, file_criteria.declared(), technologies=file_criteria.technologies()) == []
    assert HELD["scanner"] == stack_analyser.VERSION
    assert criteria.text(HELD) == register.CRITERIA_PATH.read_text(encoding="utf-8")


def test_each_criterion_is_there_once_and_names_a_consumer_that_exists():
    def once(pairs):
        assert len({key for key, _ in pairs}) == len(pairs), "a key twice"
        return dict(pairs)
    json.loads(register.CRITERIA_PATH.read_text(encoding="utf-8"), object_pairs_hook=once)
    consumers = {consumer for named in register.CRITERIA.values() for consumer in named}
    assert register.SCANNER in consumers and len(consumers) > 100
    assert [consumer for consumer in consumers - {register.SCANNER} if not (ROOT / "daodan" / consumer).is_file()] == []
    # Two spellings of one criterion: `*.yml` holds for `.YML` too.
    plain = [criterion for criterion in register.CRITERIA if not register.is_expression(criterion)]
    assert [c for c in plain if c != c.lower() and c.lower() in register.CRITERIA] == []


def test_nothing_the_lists_before_the_register_collected_is_lost():
    """One path for each entry of the lists of 30 December 2026, among those the code of that day collected."""
    before = json.loads((ROOT / "tests/fixtures/file-criteria/collected-before.json").read_text(encoding="utf-8"))
    assert len(before["paths"]) > 600
    assert [path for path in before["paths"] if not collected(path)] == []
    assert set(before["dot_folders"]) - register.READ_DOT_DIRECTORIES == set()


@pytest.mark.parametrize("path", [
    "tools/build.bash", "readme.markdown", "requirements-dev.in", "requirements/dev.in", "conan/profiles/gcc-13.2",
    "conan.lock", ".gitmodules", "api.Dockerfile.dockerignore", "configure", "gradlew", "mvnw", "go.sum", "gradle.lockfile",
    ".java-version", ".bun-version", ".bazelversion", ".meteor/packages", "src/orders.inl"])
def test_the_files_a_module_asked_for_and_nobody_collected_are_there(path):
    assert collected(path)


def test_what_nobody_asks_for_stays_out():
    for path in ("photo.heic", "docker/redis.conf", "Gemfile.lock.bak", "my-nginx.conf", "LICENSE", ".npmrc", ".idea/shop.iml"):
        assert not collected(path), path


# ---------------------------------------------------------------- no list beside it

# A file name or a suffix written in Daodan's code, known to Linguist, that no criterion collects. Each has its reason: the
# code does not look for such a file among the collected ones.
NOT_PROJECT_FILES = {
    ".5": "a coordinate of a mark", ".command": "the end of a Wireit label", ".builds": "SourceHut's folder",
    ".cps": "a file of a system package", ".pc": "a file of a system package", ".m2": "Maven's folder on this computer",
    ".mod": "the cache of Go's proxy", ".obj": "what a compiler writes", ".sha1": "a checksum to download",
    ".sha256": "a checksum to download", ".svg": "Daodan's marks", ".jsonl": "Daodan's output", ".tsv": "Daodan's output",
    ".gitattributes": "read by Git", ".gitignore": "read by Git", ".envrc": "a name in the secrets' examples",
    ".npmrc": "it may hold a token: only its presence is looked at",
    "hosts": "the name of a field", "login": "the name of a field", "profile": "the name of a field",
}


def test_no_module_looks_for_a_kind_of_file_the_register_does_not_hold():
    """The lists drifted apart because a new reader could name its files anywhere. A name or a suffix Linguist knows, written
    in the code and not collected, is a file the module will never be given."""
    catalogue = json.loads(catalog.PATH.read_text(encoding="utf-8"))
    names, suffixes = set(catalogue["filenames"]), set(catalogue["extensions"])
    found = {}
    for path in sorted((ROOT / "daodan").rglob("*.py")):
        if (ROOT / "daodan/formats") in path.parents:
            continue
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                value = node.value.removeprefix("*")
                if value in names and not collected(value) or value in suffixes and not collected(f"sample{value}"):
                    found.setdefault(value, path.relative_to(ROOT).as_posix())
    assert {value: where for value, where in found.items() if value not in NOT_PROJECT_FILES} == {}
    assert set(NOT_PROJECT_FILES) - set(found) == set(), "no longer written in the code"


# ---------------------------------------------------------------- how a criterion is read

@pytest.mark.parametrize("criterion, held, refused", [
    ("Cargo.lock", ["Cargo.lock", "api/Cargo.lock"], ["cargo.lock", "my-Cargo.lock", "Cargo.lock.bak", "Cargo.lock/a"]),
    ("makefile", ["Makefile", "src/makefile"], ["makefile.am", "makefiles"]),
    ("*.py", ["a.py", "src/B.PY", ".py"], ["a.pyc", "apy"]),
    ("*.desktop.in", ["shop.desktop.in"], ["shop.in"]),
    ("Dockerfile.*", ["api/Dockerfile.dev"], ["Dockerfile", "dockerfile.dev"]),
    ("gradle/libs.versions.toml", ["shop/gradle/libs.versions.toml"], ["libs.versions.toml", "mygradle/libs.versions.toml"]),
    (".meteor/", [".meteor/packages", "web/.meteor/release"], [".meteor/local/db", ".meteor", "meteor/packages"]),
    (".github/workflows/", [".github/workflows/ci"], ["workflows/ci", ".github/ci"]),
    ("/^compose[^/]*\\.ya?ml$/", ["compose.yaml", "api/compose.dev.yml"], ["my-compose.yml", "COMPOSE.yml"]),
    ("/(?:^|\\/)profiles\\/[^/]+$/i", ["profiles/gcc", "conan/Profiles/gcc-13"], ["profiles/a/b", "profiles"]),
    ("/^\\w+$/", ["caffe"], ["caff\u00e8"]),  # `\w` holds the characters JavaScript gives it
])
def test_a_criterion_says_by_its_form_what_it_compares(criterion, held, refused):
    one = register.Criteria([criterion])
    assert [path for path in held if PurePosixPath(path) not in one] == []
    assert [path for path in refused if PurePosixPath(path) in one] == []
    # an absolute path is read as the relative one, and the empty register holds nothing
    assert all(PurePosixPath("/work", path) in one for path in held)
    assert PurePosixPath(held[0]) not in register.Criteria(())


def test_a_criterion_makes_the_walk_enter_the_dot_folders_it_names_and_no_other():
    assert register.dot_folders([".meteor/", ".mvn/wrapper/maven-wrapper.properties", "a/.b/c/", ".env", "/\\.vscode\\/x/"]) == {
        ".meteor", ".mvn", ".b"}


# ---------------------------------------------------------------- how the register is written

INVENTORY = {"version": "9.9.9", "rules": [
    {"tech": "nginx", "files": ["nginx.conf"]}, {"tech": "circleci", "files": [".circleci/"]},
    {"tech": "docker", "files": {"pattern": "^dockerfile$", "flags": "i"}, "extensions": [".dockerfile"]},
    {"tech": "stripe", "dependencies": ["npm:stripe"]}],
    "readers": [{"tech": "rust", "reads": ["Cargo.toml", "Cargo.lock"]}, {"reads": ["*.json", {"pattern": "\\.tmpl$"}]}]}
MODULES = {"core/cargo.py": {"cargo": ("Cargo.toml", "Cargo.lock")}, "core/json.py": {None: "*.json"}}
EMPTY = {"schema": register.CRITERIA_SCHEMA, "scanner": None, "criteria": {}}


def test_a_shared_criterion_is_written_once_and_stays_until_its_last_consumer():
    both = criteria.build(EMPTY, MODULES, INVENTORY)
    assert both["criteria"] == {
        "*.dockerfile": {"stack-analyzer": ["docker"]},
        "*.json": {"core/json.py": [], "stack-analyzer": []},
        ".circleci/": {"stack-analyzer": ["circleci"]},
        "/\\.tmpl$/": {"stack-analyzer": []},
        "/^dockerfile$/i": {"stack-analyzer": ["docker"]},
        "Cargo.lock": {"core/cargo.py": ["cargo"], "stack-analyzer": ["rust"]},
        "Cargo.toml": {"core/cargo.py": ["cargo"], "stack-analyzer": ["rust"]},
        "nginx.conf": {"stack-analyzer": ["nginx"]}}
    assert both["scanner"] == "9.9.9" and criteria.check(both, MODULES, INVENTORY) == []
    # The scanner drops its reader of Rust: Daodan's own module still needs the two files.
    without = criteria.build(both, inventory={**INVENTORY, "readers": INVENTORY["readers"][1:]})
    assert without["criteria"]["Cargo.lock"] == {"core/cargo.py": ["cargo"]}
    # The module goes too, and nobody asks for them.
    assert "Cargo.lock" not in criteria.build(without, {"core/json.py": MODULES["core/json.py"]})["criteria"]
    # Small letters hold for either case, so one spelling is enough.
    spelled = criteria.build(EMPTY, {"core/make.py": {"make": ("makefile", "GNUmakefile")}, "core/b.py": {None: "Makefile"}})
    assert spelled["criteria"] == {"GNUmakefile": {"core/make.py": ["make"]}, "makefile": {"core/b.py": [], "core/make.py": ["make"]}}
    # The modules are refreshed without a release at hand: the scanner's part stays.
    assert criteria.build(both, {})["criteria"]["*.json"] == {"stack-analyzer": []}
    assert criteria.build(both, {})["scanner"] == "9.9.9"


def test_the_check_names_each_difference_between_a_consumer_and_the_register():
    held = criteria.build(EMPTY, MODULES, INVENTORY)
    gained = {**MODULES, "core/cargo.py": {"cargo": ("Cargo.toml", "Cargo.lock", "rust-toolchain")}}
    assert criteria.check(held, gained) == [
        "core/cargo.py: rust-toolchain is not in the register for it; run `daodan formats criteria`"]
    dropped = {**INVENTORY, "rules": INVENTORY["rules"][1:]}
    assert criteria.check(held, inventory=dropped) == [
        "stack-analyzer: nginx.conf is in the register, and it no longer asks for it; run `daodan formats criteria`"]
    assert criteria.check(held, {**MODULES, "core/json.py": {"npm": "*.json"}}) == [
        "core/json.py: *.json is there for other technologies; run `daodan formats criteria`"]
    assert criteria.check(held, inventory={**INVENTORY, "version": "10"}) == [
        "stack-analyzer: the register holds 9.9.9, not 10"]
    assert criteria.check(held, technologies={"cargo", "circleci", "docker", "nginx"}) == [
        "stack-analyzer: rust is not in the service registry", "stack-analyzer: rust is not in the service registry"]
    assert criteria.check({**held, "schema": "daodan/file-criteria/v0"}) == [
        "file-criteria.json: schema is not daodan/file-criteria/v1"]


@pytest.mark.parametrize("criterion, problem", [
    ("/^(?<name>x)$/", "does not compile with `re`"), ("/^x$/y", "`re` has only the flags i, m and s"),
    ("/(a)\\1/", "a back-reference would point into another expression"), ("*", "not a criterion"),
    ("a\\b", "not a criterion"), (".git/hooks/", ".git: never collected, whoever asks"),
    (".daodan/", ".daodan: never collected, whoever asks")])
def test_a_criterion_the_register_cannot_hold_is_refused(criterion, problem):
    (said,) = criteria.check(criteria.build(EMPTY, {"core/a.py": {None: criterion}}))
    assert problem in said


@pytest.mark.parametrize("broken", [
    [], {}, INVENTORY["rules"], {"rules": INVENTORY["rules"], "readers": INVENTORY["readers"]},
    {**INVENTORY, "rules": []}, {**INVENTORY, "readers": []},
    {**INVENTORY, "rules": [{"tech": "terraform", "files": {"computed": True}}]}])
def test_an_inventory_without_its_readers_its_version_or_a_rules_files_is_refused(broken):
    with pytest.raises(ValueError):
        criteria.build(EMPTY, inventory=broken)


def test_the_command_writes_the_register_and_only_compares_with_check(tmp_path, monkeypatch, capsys):
    held, inventory = tmp_path / "file-criteria.json", tmp_path / "inventory.json"
    monkeypatch.setattr(register, "CRITERIA_PATH", held)
    held.write_text(criteria.text(EMPTY), encoding="utf-8")
    inventory.write_text(json.dumps(INVENTORY), encoding="utf-8")
    known = {"cargo", "circleci", "docker", "nginx", "rust", "stripe"}

    def run(*words, modules=MODULES):
        code = catalog.main(["criteria", *words], modules=modules, technologies=known)
        said = capsys.readouterr()
        return code, said.out + said.err

    code, said = run("--check", "--catalogue", str(inventory))
    assert code == 1 and "nginx.conf is not in the register" in said
    assert held.read_text(encoding="utf-8") == criteria.text(EMPTY)  # `--check` writes nothing
    assert run("--catalogue", str(inventory)) == (0, "file-criteria.json: holds\n")
    written = held.read_text(encoding="utf-8")
    assert written == criteria.text(criteria.build(EMPTY, MODULES, INVENTORY))
    assert run("--check") == (0, "file-criteria.json: holds\n")
    code, said = run(modules={"core/a.py": {"nothing": "a.txt"}})  # an id the registry does not hold is not written
    assert code == 1 and "nothing is not in the service registry" in said and held.read_text(encoding="utf-8") == written
    inventory.write_text("{", encoding="utf-8")
    assert run("--catalogue", str(inventory))[0] == 1 and held.read_text(encoding="utf-8") == written
    with pytest.raises(SystemExit):  # the standalone package knows no module of Daodan
        catalog.main(["criteria"])


def test_a_module_that_declares_its_files_is_found_by_the_line_that_declares_them():
    declared = file_criteria.declared()
    for path, needs in declared.items():
        name = ".".join(("daodan", *PurePosixPath(path).with_suffix("").parts)).removesuffix(".__init__")
        assert importlib.import_module(name).PROJECT_FILES is needs
    assert "core/stack_recognition.py" in declared and "secrets/__init__.py" in declared


# ---------------------------------------------------------------- what stays out whoever asks

def test_the_exclusions_hold_for_a_file_the_register_asks_for(tmp_path):
    app = tmp_path / "app"
    kept = ["package.json", ".meteor/packages", "bun.lockb", ".github/CODEOWNERS", ".docker/Dockerfile",
            ".docker/Dockerfile.dev", ".docker/docker-compose.yml"]
    out = [".git/config.json", ".daodan/run.json", ".other/package.json", "node_modules/a/package.json", "ignored/a.json",
           "link.json", ".circleci", ".docker/registry.key"]
    for path in [*kept, ".docker/registry.key", "node_modules/a/package.json", ".daodan/run.json", ".other/package.json",
                 "ignored/a.json"]:
        (app / path).parent.mkdir(parents=True, exist_ok=True)
        (app / path).write_text("{}\0" if path == "bun.lockb" else "{}\n", encoding="utf-8")
    (app / ".gitignore").write_text("ignored/\n", encoding="utf-8")
    subprocess.run(["git", "init", "-q", str(app)], check=True)
    (app / ".git/config.json").write_text("{}\n", encoding="utf-8")
    (tmp_path / "outside").mkdir()
    (tmp_path / "outside/config.yml").write_text("a: 1\n", encoding="utf-8")
    os.symlink("package.json", app / "link.json")
    os.symlink(tmp_path / "outside", app / ".circleci")  # a folder a rule names, and a link out of the project
    with (app / "big.json").open("wb") as file:
        file.truncate(MAX_FILE_BYTES + 1)
    header = file_inventory.write(app, tmp_path / "inventory.sqlite")
    with open_snapshot(tmp_path / "inventory.sqlite") as store:
        rows = set(dict(store.iter_inventory()))
    assert set(kept) - rows == set()
    assert [path for path in rows if any(path == left or path.startswith(f"{left}/") for left in out)] == []
    assert [gap["path"] for gap in header["gaps"] if gap["kind"] == "file_too_large"] == ["big.json"]
    assert not {".git", ".daodan"} & tree_scope.READ_DOT_DIRECTORIES
    # Bun's lockfile says Bun by its name alone, though Git calls it binary.
    assert "bun.lockb" not in {entry["path"] for entry in header["excluded"]}
