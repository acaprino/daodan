"""The `stack` step, `daodan/core/stack_recognition.py`: stack-analyser on the files the snapshot keeps (the perimeter in,
evidence out), before `find_modules` and without the pre-map's declarations.

Only tests with `real_stack` start the release. All others replace it.

    python -B -m pytest -q -p no:cacheprovider tests/test_codebase_map_stack_recognition.py
"""
from __future__ import annotations

import contextlib
import json
import os
import subprocess
import sys
from pathlib import Path, PurePosixPath

import pytest

ROOT = Path(__file__).resolve().parents[1]

from daodan.core import container  # noqa: E402
from daodan.core import service_registry  # noqa: E402
from daodan.core import file_inventory  # noqa: E402
from daodan.core import snapshot  # noqa: E402
from daodan.core import stack_analyser  # noqa: E402
from daodan.core import stack_recognition  # noqa: E402
from daodan.core import technologies  # noqa: E402
from daodan.core.pipeline import Context, FindModules, RecognizeStack, events  # noqa: E402
from daodan.core.snapshot_store import open_snapshot  # noqa: E402
from daodan.formats import criteria, register  # noqa: E402

PAYLOAD = ROOT / "tests/fixtures/stack/py-fastapi-compose.payload.json"


def evidence(tech, kind, value, path, source="stack-analyser", **more):
    return {"tech": tech, "kind": kind, "value": value, "path": path, "source": source, **more}


def component(*items, childs=()):
    return {"name": "main", "path": ["/"], "tech": None, "techs": [], "childs": list(childs), "evidence": list(items), "mentions": [], "hostGaps": []}


def registry(*entries):
    return {"entries": list(entries)}


REDIS = {"id": "redis", "name": "Redis", "kind": "service", "type": "database", "site": "https://redis.io/",
         "mark": "marks/redis.svg"}
PYTHON = {"id": "python", "name": "Python", "kind": "project", "category": "tool", "type": "altro",
          "site": "https://www.python.org", "mark": "marks/python.svg"}
STRIPE = {"id": "stripe", "name": "Stripe", "kind": "service", "type": "gateway", "site": "https://stripe.com",
          "mark": None, "hosts": ["api.stripe.com"]}


def snapshot_of(work: Path, files: dict[str, str]) -> Path:
    """The manifest of a project of `files`, committed."""
    app = work / "app"
    for rel, text in files.items():
        (app / rel).parent.mkdir(parents=True, exist_ok=True)
        (app / rel).write_text(text, encoding="utf-8", newline="\n")
    for command in (["git", "init", "-q"], ["git", "add", "-A"],
                    ["git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "fixture"]):
        subprocess.run(command, cwd=app, check=True, capture_output=True)
    manifest = work / "snapshot/manifest.sqlite"
    snapshot.main(["write", str(app), "--out", str(manifest), "--no-engine", "--no-index", "--no-modules"])
    return manifest


def recognized(work: Path, files: dict[str, str] | None = None) -> dict:
    """`stack_recognition.run` with the registry shipped, over a project of `files` (a test that uses it takes
    `real_stack`: what the project shows is what the release recognizes)."""
    manifest = snapshot_of(work, files or {"README.md": "# app\n"})
    return stack_recognition.run(manifest, service_registry.load())



def package_signs(answer: dict) -> set[tuple]:
    """`(id, value, path, line)` of the package signs of `answer["found"]`."""
    return {(item["id"], sign["value"], sign["path"], sign["line"]) for item in answer["found"]
            for sign in item["signs"] if sign["sign"] == "package"}


# The smallest manifest that declares one package, by ecosystem: its file and its text, with the name at `%s`.
MANIFESTS = {
    "composer": ("composer.json", '{"name": "sample/app", "require": {\n  "%s": "*"\n}}\n'),
    "crates": ("Cargo.toml", '[package]\nname = "sample"\nversion = "1.0.0"\n[dependencies]\n"%s" = "*"\n'),
    "docker": ("compose.yaml", "services:\n  sample:\n    image: %s\n"),
    "go": ("go.mod", "module example.test/sample\n\nrequire %s\n"),
    "hex": ("mix.exs", 'defmodule Sample.MixProject do\n  use Mix.Project\n\n'
                       '  def project do\n    [app: :sample, version: "1.0.0", deps: deps()]\n  end\n\n'
                       '  defp deps do\n    [{:%s, ">= 0.0.0"}]\n  end\nend\n'),
    "maven": ("pom.xml", '<project xmlns="http://maven.apache.org/POM/4.0.0">\n  <modelVersion>4.0.0</modelVersion>\n'
                         "  <groupId>example</groupId><artifactId>sample</artifactId><version>1</version>\n"
                         "  <dependencies>\n    <dependency>%s</dependency>\n  </dependencies>\n</project>\n"),
    "npm": ("package.json", '{"name": "sample", "dependencies": {\n  "%s": "*"\n}}\n'),
    "nuget": ("Sample.csproj", '<Project Sdk="Microsoft.NET.Sdk">\n  <ItemGroup>\n'
                               '    <PackageReference Include="%s" />\n  </ItemGroup>\n</Project>\n'),
    "pub": ("pubspec.yaml", "name: sample\ndependencies:\n  %s: any\n"),
    "pypi": ("requirements.txt", "# sample\n%s\n"),
    "rubygems": ("Gemfile", 'source "https://rubygems.org"\ngem "%s"\n'),
}
LINELESS = ("go.mod", "mix.exs")  # cited alone: no reader of theirs gives the line of a package


def declaring(ecosystem: str, name: str) -> tuple[str, str]:
    """`(file, text)` of the smallest manifest of `ecosystem` that declares `name`, without a version where the format
    allows it. Maven and Gradle want one: a Maven name can end with it, and has 1.0.0 otherwise. `<id>:<id>.gradle.plugin` is
    the Gradle plugin of that id, by its marker artifact
    (https://docs.gradle.org/current/userguide/plugins_intermediate.html#sec:plugin_markers)."""
    file, text = MANIFESTS[ecosystem]
    if ecosystem == "go":  # a path that ends in /v2 takes a version v2 (https://go.dev/ref/mod#major-version-suffixes)
        suffix = name.rpartition("/")[2]
        name += f" {suffix if suffix[:1] == 'v' and suffix[1:].isdigit() else 'v1'}.0.0"
    elif ecosystem == "maven":
        group, artifact, version = (*name.split(":"), "1.0.0")[:3]
        if artifact == f"{group}.gradle.plugin":
            return "build.gradle.kts", f'plugins {{\n    id("{group}") version "{version}"\n}}\n'
        fields = zip(("groupId", "artifactId", "version"), (group, artifact, version))
        name = "".join(f"<{field}>{value}</{field}>" for field, value in fields)
    return file, text % name


def declared(work: Path, packages) -> dict[tuple[str, str], set[tuple[str, str]]]:
    """The `(id, value)` that a fast scan records for each `(ecosystem, name)` of `packages`, each declared alone in a
    manifest and a folder of its own. Every sign names the manifest of its package, at the line that declares it."""
    shown = {package: set() for package in packages}
    written = {}
    for number, package in enumerate(shown):
        file, text = declaring(*package)
        written[f"{number}/{file}"] = package, text
    manifest = snapshot_of(work, {path: text for path, (_, text) in written.items()})
    context = Context(manifest, events.Bus(), fast_scan=True)
    RecognizeStack.run(context)  # the stack first, then the pre-map, whose declarations give a sign its line
    FindModules.run(context)
    record = json.loads(technologies.path(manifest).read_text(encoding="utf-8"))
    signs = package_signs({"found": record["technologies"]})
    read = {item["declared_in"].partition("#")[0]
            for item in stack_recognition.ensure(manifest, service_registry.load())["packages"]}
    assert read | {path for _, _, path, _ in signs} == set(written)  # no technology from a manifest nobody read proves nothing
    for ident, value, path, line in signs:
        package, text = written[path]
        stated = value.rpartition(":")[2].removesuffix(".gradle.plugin")  # a script states a plugin's id, not its marker
        rows = [number for number, row in enumerate(text.splitlines(), 1) if stated in row]
        # An extension is what the running PHP has: no package of the pre-map, so no line.
        alone = PurePosixPath(path).name in LINELESS or value.startswith("ext-")
        assert line in rows or (alone and line is None), (path, value, line)
        shown[package].add((ident, value))
    return shown


# ---------------------------------------------------------------------------------------------- perimeter

def test_the_perimeter_skips_by_name_what_never_holds_a_snapshot_file(tmp_path, monkeypatch):
    for rel in ("web/node_modules/x.js", "api/node_modules/y.js", ".git/config", "web/src/a.ts", "gen/out.ts",
                "web/gen/keep.ts"):
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_text("x", encoding="utf-8")
    files = ["web/src/a.ts", "web/gen/keep.ts"]
    listed = []
    real = os.scandir
    monkeypatch.setattr(os, "scandir", lambda path: listed.append(Path(path)) or real(path))
    # `api` holds no snapshot file and no live folder has that name: it is skipped by name, and never entered;
    # `gen` at the root holds none either but `web/gen` is live: only that path is left out
    assert stack_recognition.perimeter(tmp_path, files, ("third_party",)) == ((".git", "api", "node_modules"),
                                                                              ("gen", "third_party"), [])
    assert sorted(p.relative_to(tmp_path).as_posix() for p in listed) == [".", "web", "web/gen", "web/src"]


def test_a_name_or_path_with_a_comma_is_an_entry_like_any_other(tmp_path):
    """The tool reads the perimeter from a file, not from a comma-separated option: no name is a case of its own."""
    for rel in ("a/x.py", "a/gen/k.py", "a,b/y.py", "c,d/keep.py", "c,d/gen/o.py", "node_modules/z.js"):
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_text("x", encoding="utf-8")
    files = ["a/x.py", "a/gen/k.py", "c,d/keep.py"]
    # `a,b` is skipped by name, `c,d/gen` goes by path (`gen` is live under `a`), `x,y` is left out by the pre-map
    assert stack_recognition.perimeter(tmp_path, files, ("x,y",)) == (("a,b", "node_modules"), ("c,d/gen", "x,y"), [])


def test_a_folder_that_cannot_be_listed_leaves_the_perimeter_to_the_fork(tmp_path):
    assert stack_recognition.perimeter(tmp_path / "gone", ["web/a.ts"], ("third_party",)) == ((), ("third_party",), [])


class Listed:
    """What `os.scandir` gives for a folder (`is_dir`), a symbolic link or a junction."""

    def __init__(self, name, what="dir"):
        self.name, self.what = name, what

    def is_dir(self, follow_symlinks=True):
        return self.what in ("dir", "junction") or (follow_symlinks and self.what == "symlink")

    def is_symlink(self):
        return self.what == "symlink"

    def is_junction(self):
        return self.what == "junction"


def test_the_perimeter_never_follows_a_symbolic_link_or_a_junction(tmp_path, monkeypatch):
    listing, entered = {tmp_path: [Listed("real"), Listed("other"), Listed("sym", "symlink"), Listed("junc", "junction")],
                        tmp_path / "real": []}, []

    def scandir(path):
        entered.append(Path(path))
        return contextlib.nullcontext(listing[Path(path)])

    monkeypatch.setattr(os, "scandir", scandir)
    files = ["real/a.py", "sym/b.py", "junc/c.py"]  # the snapshot names a file under each, even under the links
    assert stack_recognition.perimeter(tmp_path, files, ()) == (("other",), ("junc", "sym"), [])
    assert sorted(entered) == [tmp_path, tmp_path / "real"]


# ---------------------------------------------------------------------------------------------- evidence out

def test_evidence_is_collected_from_every_component_once():
    same = evidence("redis", "package", "redis", "/pyproject.toml", line=7)
    deep = component(evidence("redis", "image", "redis", "/docker-compose.yml"))
    payload = component(same, childs=[component(dict(same), childs=[deep]), component(evidence("redis", "file", "x", "/x"))])
    out, gaps = stack_recognition.found(payload, registry(REDIS), {"pyproject.toml", "docker-compose.yml", "x"}, ())
    assert gaps == []
    assert [(s["sign"], s["value"], s["path"], s["line"]) for s in out[0]["signs"]] == [
        ("file", "x", "x", None), ("package", "redis", "docker-compose.yml", None), ("package", "redis", "pyproject.toml", 7)]


def test_the_same_evidence_from_two_sources_stays_two_signs():
    out, _ = stack_recognition.found(component(evidence("redis", "package", "redis", "/a.toml", "stack-analyser"),
                                        evidence("redis", "package", "redis", "/a.toml", "other")),
                              registry(REDIS), {"a.toml"}, ())
    assert [s["source"] for s in out[0]["signs"]] == ["stack-analyser", "other"]


def test_evidence_is_kept_only_for_a_file_of_the_snapshot_and_never_under_a_path_it_leaves_out():
    """Whatever its source: the step sends no declaration, and evidence of a file the snapshot lacks is dropped and said."""
    payload = component(
        evidence("redis", "package", "redis", "/pyproject.toml"),  # in the snapshot: kept
        evidence("redis", "package", "redis", "/missing.toml"),  # outside the snapshot: dropped, and said
        evidence("redis", "package", "aioredis", "/.github/workflows/x.yml", "renovate@41"),  # outside, of another source
        evidence("redis", "package", "redis", "/vendor/web/package.json"))  # excluded: dropped
    out, gaps = stack_recognition.found(payload, registry(REDIS), {"pyproject.toml", "vendor/web/package.json"}, ("vendor",))
    assert [(s["path"], s["source"]) for s in out[0]["signs"]] == [("pyproject.toml", "stack-analyser")]
    assert gaps == [{"kind": "evidence_outside_snapshot", "count": 2,
                     "paths": [".github/workflows/x.yml", "missing.toml"]}]  # not the excluded one


def test_the_evidence_the_snapshot_lacks_is_counted_with_its_first_five_distinct_paths_sorted():
    items = [evidence("redis", "package", "redis", f"/{name}.toml", line=line)
             for name, line in (("g", 1), ("b", 1), ("b", 2), ("e", 1), ("a", 1), ("f", 1), ("c", 1), ("d", 1))]
    out, gaps = stack_recognition.found(component(*items, evidence("python", "extension", ".py", "/x/y.py")), registry(REDIS), set(), ())
    assert out == [] and gaps == [{"kind": "evidence_outside_snapshot", "count": 9,
                                   "paths": ["a.toml", "b.toml", "c.toml", "d.toml", "e.toml"]}]


def test_evidence_without_a_technology_is_not_counted_as_outside_the_snapshot():
    gaps = stack_recognition.found(component(evidence(None, "package", "x", "/missing.toml")), registry(), set(), ())[1]
    assert gaps == [{"kind": "evidence_without_technology", "count": 1}]


@pytest.mark.parametrize("locations", [("/sdk",), ("/sdk/app.d.ts",), ("/sdk", "/sdk/app.d.ts")],
                         ids=["directory", "file", "both"])
def test_extension_evidence_names_one_inventoried_file_with_the_reported_suffix(locations):
    payload = component(*(evidence("typescript", "extension", ".d.ts", path) for path in locations))
    files = {"sdk/.d.ts", "sdk/A.D.TS", "sdk/a.d.ts", "sdk/a/child.d.ts", "sdk/aa.ts",
             "sdk/app.d.ts", "sdk/z.d.ts", "elsewhere/a.d.ts"}
    [entry], gaps = stack_recognition.found(payload, registry({"id": "typescript"}), files, ("sdk/a.d.ts",))
    assert gaps == []
    assert entry["id"] == "typescript" and entry["signs"] == [
        {"sign": "extension", "value": ".d.ts", "path": "sdk/app.d.ts", "line": None,
         "source": "stack-analyser", "strength": "declared"}]


def test_evidence_without_a_technology_is_one_gap_with_its_count():
    nameless = evidence(None, "package", "x", "/a.toml")
    payload = component(nameless, {"kind": "file", "value": "y", "path": "/a.toml", "source": "stack-analyser"},
                        childs=[component(dict(nameless))])
    assert stack_recognition.found(payload, registry(), {"a.toml"}, ()) == (
        [], [{"kind": "evidence_without_technology", "count": 2}])


def test_an_environment_variable_is_a_mention(tmp_path, monkeypatch):
    manifest = snapshot_of(tmp_path, {"api/pay.py": "import os\nKEY = os.environ['REDIS_URL']\n"})
    payload = component(evidence("redis", "env", "REDIS_URL", "/api/pay.py", line=2))
    monkeypatch.setattr(stack_analyser, "run", lambda *args, **kwargs: payload)
    record = technologies.derive(manifest, registry(REDIS), {"packages": [], "excluded": []})
    assert record["technologies"] == []
    assert [(e["id"], [(s["sign"], s["strength"]) for s in e["signs"]]) for e in record["mentioned"]] == [
        ("redis", [("env", "mentioned")])]
    assert "source" not in record["mentioned"][0]


def test_an_id_the_registry_lacks_still_comes_out_with_a_gap():
    out, gaps = stack_recognition.found(component(evidence("setuptools", "package", "setuptools", "/pyproject.toml")),
                                 registry(REDIS), {"pyproject.toml"}, ())
    assert out == [{"id": "setuptools", "name": "setuptools", "kind": "project", "category": "framework", "type": None,
                    "site": None, "mark": None, "source": "registry",
                    "signs": [{"sign": "package", "value": "setuptools", "path": "pyproject.toml", "line": None,
                               "strength": "declared", "source": "stack-analyser"}]}]
    assert gaps == [{"kind": "not_in_registry", "entry": "setuptools"}]


def test_an_entry_takes_its_fields_from_the_registry_and_comes_in_the_order_of_its_id():
    items = [evidence(t, "file", "f", "/f") for t in ("redis", "python")]
    out, gaps = stack_recognition.found(component(*items), registry(REDIS, PYTHON), {"f"}, ())
    assert [(e["id"], e["name"], e["kind"], e["category"], e["type"], e["site"], e["mark"], e["source"]) for e in out] == [
        ("python", "Python", "project", "tool", "altro", "https://www.python.org", "marks/python.svg", "registry"),
        ("redis", "Redis", "service", "service", "database", "https://redis.io/", "marks/redis.svg", "registry")]
    assert gaps == []


def test_the_signs_of_an_entry_are_ordered_as_service_registry_orders_them():
    items = [evidence("redis", "package", "redis", "/b.toml", line=2), evidence("redis", "package", "aioredis", "/b.toml", line=2),
             evidence("redis", "package", "redis", "/a.toml"), evidence("redis", "env", "REDIS_URL", "/z.py", line=1),
             evidence("redis", "package", "redis", "/b.toml", line=1)]
    out, _ = stack_recognition.found(component(*items), registry(REDIS), {"a.toml", "b.toml", "z.py"}, ())
    assert [(s["sign"], s["path"], s["line"], s["value"]) for s in out[0]["signs"]] == [
        ("env", "z.py", 1, "REDIS_URL"), ("package", "a.toml", None, "redis"), ("package", "b.toml", 1, "redis"),
        ("package", "b.toml", 2, "aioredis"), ("package", "b.toml", 2, "redis")]


def test_every_sign_carries_its_source_and_its_strength():
    items = [evidence("redis", "env", "REDIS_URL", "/a.py", "stack-analyser", line=1),
             evidence("redis", "image", "redis", "/c.yml", "daodan-compose")]
    out, _ = stack_recognition.found(component(*items), registry(REDIS), {"a.py", "c.yml"}, ())
    assert [(s["sign"], s["strength"], s["source"]) for s in out[0]["signs"]] == [
        ("env", "mentioned", "stack-analyser"), ("package", "declared", "daodan-compose")]


def test_the_recorded_payload_gives_the_expected_technologies():
    payload = json.loads(PAYLOAD.read_text(encoding="utf-8"))
    files = {"docker-compose.yml", "Dockerfile", "pyproject.toml", "app/__init__.py", "app/main.py"}
    out, gaps = stack_recognition.found(payload, service_registry.load(), files, ())
    assert {e["id"] for e in out} == {"docker", "fastapi", "postgresql", "python", "redis", "setuptools", "sqlalchemy"}
    assert gaps == []  # every rule of the release is an entry of the registry
    by_id = {e["id"]: e for e in out}
    assert [(s["sign"], s["path"]) for s in by_id["python"]["signs"]] == [
        ("extension", "app/__init__.py"), ("package", "Dockerfile")]
    assert [(s["sign"], s["path"]) for s in by_id["redis"]["signs"]] == [("package", "docker-compose.yml"),
                                                                         ("package", "pyproject.toml")]
    assert (by_id["redis"]["kind"], by_id["fastapi"]["kind"]) == ("service", "project")


# ---------------------------------------------------------------------------------------------- recognize

FILES = {"api/pay.py": 'import requests\nURL = "https://api.stripe.com/v1/charges"\n',
         "api/requirements.txt": "redis==5.0\n", "api/gen/out.py": "X = 1\n", "Dockerfile": "FROM python:3.12-slim\n",
         ".gitignore": "node_modules/\n", ".gitattributes": "api/gen/** linguist-generated\n"}
REGISTRY = registry(REDIS, PYTHON, STRIPE)
FORK = component(evidence("redis", "package", "redis", "/api/requirements.txt", line=1),
                 evidence("python", "image", "python", "/Dockerfile"), evidence("python", "extension", ".py", "/api"),
                 evidence("redis", "package", "redis", "/api/node_modules/x.js"))
FORK["mentions"] = [{"tech": "stripe", "host": "api.stripe.com", "path": "api/pay.py", "line": 2}]
# the tool read `node_modules/x.js` by itself, a file the snapshot lacks: said, not silent
OUTSIDE = {"kind": "evidence_outside_snapshot", "count": 1, "paths": ["api/node_modules/x.js"]}


@pytest.fixture(scope="module")
def manifest(tmp_path_factory):
    """The snapshot of FILES; `node_modules` is on the disk and in the `.gitignore`, never in the snapshot."""
    work = tmp_path_factory.mktemp("fork-stack")
    (work / "app/api/node_modules").mkdir(parents=True)
    (work / "app/api/node_modules/x.js").write_text("var a = 1;\n", encoding="utf-8")
    return snapshot_of(work, FILES)


@pytest.fixture
def started(monkeypatch):
    calls = []

    def run(project, **kwargs):
        calls.append((Path(project), kwargs))
        return FORK

    monkeypatch.setattr(stack_analyser, "run", run)
    return calls


def test_run_sends_the_perimeter_and_no_declaration_and_answers_in_the_shape_of_service_registry_run(manifest, started):
    """The perimeter leaves out what the snapshot's header excludes (`api/gen`, generated by `.gitattributes`), and nothing
    is declared. The files Linguist calls vendored (`.gitignore`, `.gitattributes`) stay in: they are evidence (D01.2)."""
    answer = stack_recognition.run(manifest, REGISTRY)
    [(project, kwargs)] = started
    assert project != (manifest.parents[1] / "app").resolve()
    assert not project.exists()
    assert kwargs == {"skip_dirs": (".git", "gen", "node_modules"), "ignore": ("api/gen",)}
    assert list(answer) == ["found", "checkers", "gaps", "ran"] and answer["gaps"] == [OUTSIDE]
    assert answer["ran"] == ["stack-analyser"]
    assert answer["checkers"] == [{"checker": "stack-analyser", "state": "ran"}]
    assert [e["id"] for e in answer["found"]] == ["python", "redis", "stripe"]
    by_id = {e["id"]: e for e in answer["found"]}
    assert by_id["redis"]["signs"] == [{"sign": "package", "value": "redis", "path": "api/requirements.txt", "line": 1,
                                        "strength": "declared", "source": "stack-analyser"}]
    assert by_id["stripe"]["signs"] == [{"sign": "host", "value": "api.stripe.com", "path": "api/pay.py", "line": 2,
                                         "strength": "mentioned", "source": f"stack-analyser@{stack_analyser.VERSION}"}]
    assert by_id["stripe"]["kind"] == "service"


def test_a_fork_that_fails_leaves_a_gap_without_rescanning(manifest, monkeypatch):
    def broken(project, **kwargs):
        raise container.Gap("stack-analyser failed (exit 1): boom", "analyze again")

    monkeypatch.setattr(stack_analyser, "run", broken)
    answer = stack_recognition.run(manifest, REGISTRY)
    reason = "stack-analyser failed (exit 1): boom (analyze again)"
    assert answer["checkers"] == [{"checker": "stack-analyser", "state": "failed", "reason": reason}]
    assert answer["gaps"] == [{"kind": "checker_failed", "checker": "stack-analyser", "detail": reason}]
    assert answer["found"] == [] and answer["ran"] == []


@pytest.mark.parametrize("response", [{}, {"mentions": [], "hostGaps": []}, {"evidence": "canary", "childs": []}])
def test_an_invalid_root_is_not_a_successful_empty_scan(manifest, monkeypatch, response):
    monkeypatch.setattr(stack_analyser, "run", lambda *args, **kwargs: response)
    record = stack_recognition.run(manifest, REGISTRY)
    assert record["ran"] == [] and stack_recognition.tools(record) is None
    assert record["gaps"][0]["kind"] == "checker_failed" and "canary" not in str(record)


def test_lone_surrogates_cannot_prevent_publishing_valid_mentions(tmp_path, monkeypatch):
    manifest = snapshot_of(tmp_path, FILES)
    bad = evidence("redis", "package", "\ud800", "/api/requirements.txt")
    response = {**FORK, "evidence": [bad], "declarations": [
        {"source": "stack-analyser", "type": "npm", "name": "\ud800", "path": "api/pay.py"}]}
    monkeypatch.setattr(stack_analyser, "run", lambda *args, **kwargs: response)
    record = stack_recognition.ensure(manifest, REGISTRY)
    assert record["gaps"] == [{"kind": "evidence_malformed", "count": 2}]
    assert [entry["id"] for entry in record["found"]] == ["stripe"]
    assert stack_recognition.recorded(manifest) == record


def test_failure_cleaning_the_verified_copy_publishes_no_signs(manifest, started, tmp_path, monkeypatch):
    @contextlib.contextmanager
    def failing_cleanup(**kwargs):
        yield tmp_path
        raise PermissionError("canary")

    monkeypatch.setattr(stack_recognition.tempfile, "TemporaryDirectory", failing_cleanup)
    record = stack_recognition.run(manifest, REGISTRY)
    assert len(started) == 1
    assert record["ran"] == [] and record["found"] == [] and "packages" not in record
    assert record["checkers"] == [{"checker": "stack-analyser", "state": "failed", "reason": "PermissionError"}]
    assert "canary" not in str(record)


@pytest.mark.parametrize("error", [RuntimeError, ValueError, OSError])
def test_an_error_the_tool_does_not_name_is_a_gap_too(manifest, monkeypatch, error):
    def broken(project, **kwargs):
        raise error("https://user:canary@api.stripe.com")

    monkeypatch.setattr(stack_analyser, "run", broken)
    answer = stack_recognition.run(manifest, REGISTRY)
    assert answer["checkers"][0]["state"] == "failed"
    assert error.__name__ in str(answer) and "canary" not in str(answer)
    assert answer["ran"] == [] and answer["found"] == []


def test_dynamic_candidates_only_reach_the_private_review_input(tmp_path, monkeypatch):
    manifest = snapshot_of(tmp_path, FILES)
    hint = {**FORK["mentions"][0], "basis": "domain"}
    bad = [None, {**hint, "basis": "https://canary"}, {**hint, "line": False},
           {**hint, "path": "outside.py"}, {**hint, "tech": "redis"},
           {**hint, "host": "https://api.stripe.com/?canary"}, {**hint, "url": "canary"}]
    other = {**hint, "basis": "variable"}
    payload = {**FORK, "mentions": [], "hostHints": [hint, hint, other, *bad]}
    monkeypatch.setattr(stack_analyser, "run", lambda *_a, **_kw: payload)
    record = stack_recognition.ensure(manifest, REGISTRY)
    assert record["host_hints"] == [{**h, "source": stack_recognition.HOST_SOURCE} for h in (hint, other)]
    assert not any(e["id"] == "stripe" for e in record["found"])
    assert {"kind": "evidence_malformed", "count": len(bad)} in record["gaps"]
    assert "canary" not in stack_recognition.path(manifest).read_text(encoding="utf-8")


def test_partial_results_keep_only_catalogued_mentions_on_verified_files(tmp_path, monkeypatch):
    manifest = snapshot_of(tmp_path, FILES)
    site = FORK["mentions"][0]
    bad = [None, [], {**site, "host": "https://api.stripe.com/?canary"}, {**site, "tech": "redis"},
           {**site, "path": "../leak"}, {**site, "line": True}, {**site, "line": 0},
           {**site, "line": None}, {**site, "tech": []}, {**site, "extra": "canary"}]
    payload = {**FORK, "mentions": [site, *bad],
               "childs": [{"mentions": [site, {**site, "line": 1}]}, {"mentions": "canary"}],
               "hostGaps": [{"path": "api/pay.py", "reason": "parser"},
                            {"path": "api/pay.py", "reason": "canary"}]}
    monkeypatch.setattr(stack_analyser, "run", lambda *_a, **_kw: payload)
    answer = stack_recognition.ensure(manifest, REGISTRY)
    assert "canary" not in stack_recognition.path(manifest).read_text(encoding="utf-8")
    signs = next(e["signs"] for e in answer["found"] if e["id"] == "stripe")
    assert [s["line"] for s in signs] == [1, 2]
    assert all(s["strength"] == "mentioned" for s in signs)
    assert stack_recognition.ids(answer) == ["python", "redis"]
    assert {"kind": "evidence_malformed", "count": len(bad) + 2} in answer["gaps"]
    assert {"kind": "host_values_unreadable", "path": "api/pay.py", "reason": "parser"} in answer["gaps"]


@pytest.mark.parametrize("partial", [
    {"childs": [], "evidence": FORK["evidence"]},
    {**FORK, "mentions": [], "hostGaps": [{"path": "api/pay.py", "reason": "parser"}]},
    {**FORK, "mentions": [], "lockfiles": [{"path": "api/requirements.txt", "packages": [], "reason": "parser"}]},
])
def test_retry_an_incomplete_projection_once_and_reuse_a_verified_result(tmp_path, monkeypatch, partial):
    manifest = snapshot_of(tmp_path, FILES)
    answers = iter([partial, FORK])
    monkeypatch.setattr(stack_analyser, "run", lambda *args, **kwargs: next(answers))
    incomplete = stack_recognition.ensure(manifest, REGISTRY)
    assert {e["id"] for e in incomplete["found"]} == {"redis", "python"}
    assert any(g["kind"] in {"host_contract_missing", "host_values_unreadable", "lockfile_unreadable"}
               for g in incomplete["gaps"])
    assert stack_recognition.ensure(manifest, REGISTRY) == incomplete
    complete = stack_recognition.ensure(manifest, REGISTRY, retry_failed=True)
    assert [s["line"] for e in complete["found"] if e["id"] == "stripe" for s in e["signs"]] == [2]
    assert stack_recognition.ensure(manifest, REGISTRY, retry_failed=True) == complete


def test_a_lockfile_keeps_its_valid_releases_and_says_what_is_missing():
    lock = {"path": "web/yarn.lock", "type": "npm", "packages": [["vue", "3.5.0"], ["vitest", "3.2.4", "dev"]], "ignored": 2,
            "origins": {"": ["vitest"], "file:": ["local"], "https://npm.example.org": ["vue", "https://example.org/a.tgz", 1],
                        "git+https://user:example-only@npm.example.org/forked.git": ["forked"]}}
    origins = {"": ["vitest"], "file:": ["local"], "https://npm.example.org": ["vue", "forked"]}
    bad = [None, {}, {**lock, "path": "../yarn.lock"}, {**lock, "path": 1}, {**lock, "packages": {}},
           {**lock, "type": "unknown"}, {**lock, "type": None}, {**lock, "ignored": 0}, {**lock, "ignored": True},
           {**lock, "reason": "/home/user/project"}, {**lock, "origins": ["vue"]}, {**lock, "origins": {"file:": "vue"}},
           {**lock, "origins": {"ssh://\ud800.example.org": ["vue"]}}]
    rows = [["serde", "1.0.228"], ["alone"], ["number", 1], ["blank", " "], "text",
            ["private", "https://user:example-only@example.org/a.tgz"]]
    payload = {**component(), "lockfiles": [
        lock, {"path": "api/Cargo.lock", "type": "cargo", "packages": rows, "reason": "invalid"},
        {"path": "uv.lock", "packages": [], "reason": "parser", "origins": {"file:": ["own"]}},
        {"path": "Gemfile.lock", "packages": [], "ignored": 3},
        {**lock, "path": "vendor/yarn.lock"}, *bad]}
    files, lockfiles = {"web/yarn.lock", "api/Cargo.lock", "uv.lock", "Gemfile.lock", "vendor/yarn.lock"}, []
    _, gaps = stack_recognition.found(payload, REGISTRY, files, ("vendor",), lockfiles=lockfiles)
    assert lockfiles == [
        {"path": "web/yarn.lock", "ecosystem": "npm", "packages": lock["packages"], "origins": origins, "ignored": 2},
        {"path": "api/Cargo.lock", "ecosystem": "crates", "packages": rows[:1]}, {"path": "Gemfile.lock", "ignored": 3}]
    assert gaps == [{"kind": "lockfile_unreadable", "path": "api/Cargo.lock", "reason": "invalid"},
                    {"kind": "lockfile_unreadable", "path": "uv.lock", "reason": "parser"},
                    {"kind": "evidence_malformed", "count": len(bad) + len(rows) - 1}]


def test_a_lockfile_marked_as_generated_is_still_evidence():
    """`*.lock linguist-generated` folds it in a diff. A folder that is generated as a whole stays out."""
    left_out = stack_recognition._left_out({"excluded": [{"path": path, "why": "generated"} for path in (
        "web/yarn.lock", "api/pylock.dev.toml", "api/client.py", "gen/")]})
    assert left_out == ("api/client.py", "gen/")


def test_the_lockfiles_are_the_ones_the_scanner_reads(real_stack, tmp_path):
    """Every name the scanner asks for and every one of `LOCKFILES`, each alone in a folder: what it answers as a lockfile
    is what Daodan takes for one. A name on one side only would lose the releases of a lockfile marked as generated, or
    keep a generated file that is no lockfile."""
    written = tmp_path / "inventory.json"
    subprocess.run([stack_analyser.node(tmp_path), stack_analyser.cli(), "--inventory", written], check=True)
    [reads] = [reader["reads"] for reader in json.loads(written.read_text(encoding="utf-8"))["readers"] if "tech" not in reader]
    names = {name for name in reads if isinstance(name, str) and not {"*", "/"} & set(name)}
    names |= {"pylock.dev.toml", *stack_recognition.LOCKFILES}
    # A Node lockfile is answered when it is well formed: any other text in it is a gap, as in a manifest.
    npm = '{"packages": {}}'
    empty = {"bun.lock": '{"lockfileVersion": 1, "workspaces": {"": {}}, "packages": {}}', "npm-shrinkwrap.json": npm,
             "package-lock.json": npm, "pnpm-lock.yaml": "lockfileVersion: '9.0'\nimporters: {}\n", "yarn.lock": ""}
    for at, name in enumerate(sorted(names)):
        folder = tmp_path / "app" / str(at)
        folder.mkdir(parents=True)
        (folder / name).write_text(empty.get(name, "x\n"), encoding="utf-8")
    answer = stack_analyser.run(tmp_path / "app")
    read = {Path(lock["path"]).name for field in ("lockfiles", "nodeLocks", "npmLocks") for lock in answer[field]}
    assert read == {name for name in names if stack_recognition._is_lockfile(name)}


def test_an_untrusted_host_cannot_be_smuggled_in_as_a_declaration():
    fake = evidence("stripe", "host", "https://api.stripe.com/?canary", "a.py", line=1)
    entries, gaps = stack_recognition.found(component(fake), REGISTRY, {"a.py"}, ())
    assert entries == [] and gaps == [{"kind": "evidence_malformed", "count": 1}]


# ---------------------------------------------------------------------------------------------- the five changes

def test_no_file_is_in_the_perimeter_for_its_name(tmp_path, started):
    """The owner's rule of 10 December 2026, what is in the project is in the project: the tool opens an environment
    file (`.env.example`) and a file whose name speaks of secrets (`server.pem`) as any other file of a live folder."""
    manifest = snapshot_of(tmp_path, {"web/src/a.ts": "export {}\n", "web/package.json": "{}\n"})
    for rel in ("web/.env.example", "web/src/.env.sample", ".env.template", "web/server.pem", "web/src/notes.txt"):
        (tmp_path / "app" / rel).write_text("KEY=1\n", encoding="utf-8")
    stack_recognition.run(manifest, REGISTRY)
    [(_, kwargs)] = started
    assert kwargs["ignore"] == ()


def test_an_image_an_action_and_a_terraform_resource_are_package_signs():
    items = [evidence("redis", kind, kind, "/f") for kind in ("package", "image", "action", "terraform", "file", "source")]
    out, _ = stack_recognition.found(component(*items, evidence("redis", "env", "REDIS_URL", "/f")),
                                     registry(REDIS), {"f"}, ())
    assert sorted((s["value"], s["sign"], s["strength"]) for s in out[0]["signs"]) == [
        ("REDIS_URL", "env", "mentioned"), ("action", "package", "declared"), ("file", "file", "declared"),
        ("image", "package", "declared"), ("package", "package", "declared"), ("source", "source", "declared"),
        ("terraform", "package", "declared")]


def test_a_malformed_evidence_item_is_counted_not_raised():
    good = evidence("redis", "package", "redis", "/a.toml", line=2)
    broken = [{"tech": "redis", "value": "x", "path": "/a.toml", "source": "stack-analyser"},  # no kind
              {"tech": "redis", "kind": "package", "value": "x", "path": "/a.toml"},  # no source
              {"tech": "redis", "kind": "package", "value": ["x"], "path": "/a.toml", "source": "s"},  # not text
              {"tech": "redis", "kind": "package", "value": "x", "path": None, "source": "s"},
              {"tech": 7, "kind": "package", "value": "x", "path": "/a.toml", "source": "s"},
              {**good, "line": "2"}, "evidence", 5, None]
    payload = component(good, *broken, childs=[component(*broken[:1]), "child", {"evidence": 5}])
    out, gaps = stack_recognition.found(payload, registry(REDIS), {"a.toml"}, ())
    assert [(s["path"], s["line"]) for s in out[0]["signs"]] == [("a.toml", 2)]
    assert gaps == [{"kind": "evidence_malformed", "count": len(broken) + 4}]


def test_a_perimeter_entry_the_fork_would_refuse_is_left_out_with_a_gap(tmp_path, started, monkeypatch):
    """The tool exits with an error for a folder name with a separator and for a path with a drive letter or `..`: such an
    entry is left out and said, and a name with a comma is no longer a case of its own."""
    manifest = snapshot_of(tmp_path, {"a/x.py": "x\n", "a/gen/k.py": "x\n"})
    for rel in ("back\\slash/y.py", "c,d/z.py", "gen2,x/w.py", "node_modules/z.js"):  # on the disk, not in the snapshot
        (tmp_path / "app" / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / "app" / rel).write_text("x", encoding="utf-8")
    left_out = ("C:/x/", "a/../b", "up\\..\\y", "gen/p,q", "third_party")  # as an excluded of the header could name
    monkeypatch.setattr(stack_recognition, "_left_out", lambda header: left_out)
    answer = stack_recognition.run(manifest, REGISTRY)
    [(_, kwargs)] = started
    # `back\slash` is no name for `skipDirs` but is a path for `ignore`: the tool does not enter it
    assert kwargs["skip_dirs"] == (".git", "c,d", "gen2,x", "node_modules")
    assert kwargs["ignore"] == ("back\\slash", "gen/p,q", "third_party")
    assert [g for g in answer["gaps"] if g["kind"] == "perimeter_entry_left_out"] == [
        {"kind": "perimeter_entry_left_out", "option": "ignore", "entry": "C:/x"},
        {"kind": "perimeter_entry_left_out", "option": "ignore", "entry": "a/../b"},
        {"kind": "perimeter_entry_left_out", "option": "ignore", "entry": "up\\..\\y"}]


def test_the_store_is_closed_while_the_fork_runs(manifest, monkeypatch):
    state = {"open": 0, "opened": 0, "during": []}
    real = stack_recognition.open_snapshot

    @contextlib.contextmanager
    def tracked(path):
        state["open"] += 1
        state["opened"] += 1
        try:
            with real(path) as store:
                yield store
        finally:
            state["open"] -= 1

    def tool(project, **kwargs):
        state["during"].append(state["open"])
        return FORK

    monkeypatch.setattr(stack_recognition, "open_snapshot", tracked)
    monkeypatch.setattr(stack_analyser, "run", tool)
    answer = stack_recognition.run(manifest, REGISTRY)
    assert state["during"] == [0] and state["open"] == 0
    assert state["opened"] == 1
    assert any(e["id"] == "stripe" for e in answer["found"])


def test_a_legacy_inventory_requires_refresh_before_stack_reads_source(tmp_path, monkeypatch):
    from daodan.core import confinement
    from daodan.core.snapshot_store import SnapshotWriter

    root = tmp_path / "app"
    root.mkdir()
    (root / "app.py").write_text("import redis\n", encoding="utf-8")
    manifest = tmp_path / "legacy.sqlite"
    with SnapshotWriter(manifest) as writer:
        writer.put_inventory("app.py", {"size": 13, "mtime": 0.0, "language": "python"})
        writer.finish({"schema": 1, "root": root.resolve().as_posix(), "target": ".", "reading": "not-started"})

    def unexpected(*_args, **_kwargs):
        pytest.fail("unverified source was read")

    monkeypatch.setattr(confinement, "read_source", unexpected)
    monkeypatch.setattr(stack_analyser, "run", unexpected)
    record = stack_recognition.run(manifest, registry(REDIS))
    assert stack_recognition.tools(record) is None
    assert any(gap.get("kind") == "checker_failed" and "refresh the snapshot" in gap.get("detail", "")
               for gap in record["gaps"])


def test_a_stack_scan_rejects_changed_inputs_even_without_findings(tmp_path, monkeypatch):
    manifest = snapshot_of(tmp_path, {"api/requirements.txt": "redis==1\n"})
    (tmp_path / "app/api/requirements.txt").write_text("# no dependencies\n", encoding="utf-8")

    calls = []
    monkeypatch.setattr(stack_analyser, "run", lambda *args, **kwargs: calls.append(args) or component())
    record = stack_recognition.run(manifest, registry(REDIS))
    assert calls == []
    assert record["found"] == []
    assert stack_recognition.tools(record) is None
    assert any("source changed since the snapshot" in gap.get("detail", "") for gap in record["gaps"])


def test_a_stack_scan_reads_the_verified_copy_if_the_source_moves(tmp_path, monkeypatch):
    manifest = snapshot_of(tmp_path, {"api/requirements.txt": "redis==1\n"})

    def scan(copy, **_kwargs):
        (tmp_path / "app/api/requirements.txt").write_text("# no dependencies\n", encoding="utf-8")
        assert (copy / "api/requirements.txt").read_text(encoding="utf-8") == "redis==1\n"
        return component(evidence("redis", "package", "redis", "/api/requirements.txt"))

    monkeypatch.setattr(stack_analyser, "run", scan)
    record = stack_recognition.run(manifest, registry(REDIS))
    assert [entry["id"] for entry in record["found"]] == ["redis"]


# ---------------------------------------------------------------------------------------------- the review of B2

def inventory_of(work: Path, files: dict[str, str]) -> Path:
    """The manifest the inventory step alone writes (`stack` runs before `parse`): the `files` table is empty."""
    app = work / "app"
    for rel, text in files.items():
        (app / rel).parent.mkdir(parents=True, exist_ok=True)
        (app / rel).write_text(text, encoding="utf-8", newline="\n")
    for command in (["git", "init", "-q"], ["git", "add", "-A"],
                    ["git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "fixture"]):
        subprocess.run(command, cwd=app, check=True, capture_output=True)
    manifest = work / "snapshot/manifest.sqlite"
    manifest.parent.mkdir(parents=True, exist_ok=True)
    file_inventory.write(app, manifest)
    return manifest


def test_the_files_come_from_the_inventory_not_from_the_parse_table(tmp_path, started):
    manifest = inventory_of(tmp_path, FILES)
    with open_snapshot(manifest) as store:
        assert dict(store.iter_file_headers_only()) == {}  # the `parse` step has not run
    (tmp_path / "app/api/node_modules").mkdir()
    (tmp_path / "app/api/node_modules/x.js").write_text("var a = 1;\n", encoding="utf-8")
    answer = stack_recognition.run(manifest, REGISTRY)
    [(_, kwargs)] = started
    assert kwargs["skip_dirs"] == (".git", "gen", "node_modules")  # `api` is live
    assert kwargs["ignore"] == ("api/gen",)  # vendored files stay evidence; generated ones are left out
    assert answer["gaps"] == [OUTSIDE]  # the evidence in an inventoried file is kept, the other is dropped
    by_id = {e["id"]: e for e in answer["found"]}
    assert [s["path"] for s in by_id["redis"]["signs"]] == ["api/requirements.txt"]
    assert [s["value"] for s in by_id["stripe"]["signs"]] == ["api.stripe.com"]  # the host mention is read


def test_extension_evidence_respects_content_and_the_cited_folder(tmp_path, monkeypatch):
    manifest = inventory_of(tmp_path, {
        "i18n/app_it.ts": '<?xml version="1.0"?>\n<!DOCTYPE TS>\n<TS/>\n',
        "i18n/generated/main.ts": "export {};\n",
        "web/start.ts": "export {};\n",
    })
    payload = component(*(evidence("typescript", "extension", ".ts", path)
                          for path in ("/i18n", "/i18n/app_it.ts", "/web")))
    monkeypatch.setattr(stack_analyser, "run", lambda *args, **kwargs: payload)
    record = stack_recognition.run(manifest, registry({"id": "typescript"}))
    assert record["gaps"] == []
    [entry] = record["found"]
    assert [s["path"] for s in entry["signs"]] == ["web/start.ts"]


WORKFLOW = ".github/workflows/x.yml"
PAGES = ("on: push\njobs:\n  deploy:\n    runs-on: ubuntu-latest\n    steps:\n      - uses: actions/checkout@v4\n"
         "      - uses: actions/deploy-pages@v4\n")


def test_a_ci_workflow_reaches_the_stack_and_git_s_store_stays_out(tmp_path, monkeypatch):
    """`.github` is in the perimeter (`file_formats.READ_DOT_DIRECTORIES`) and not left out by Linguist's vendor expression
    for it; `.git` is skipped by name and its files are no evidence."""
    manifest = inventory_of(tmp_path, {"README.md": "# app\n", WORKFLOW: PAGES})
    with open_snapshot(manifest) as store:
        assert WORKFLOW in dict(store.iter_inventory())
        assert store["excluded"] == [{"path": "README.md", "why": "documentation"}]  # the workflow is not vendored
    started = []
    monkeypatch.setattr(stack_analyser, "run", lambda project, **kwargs: started.append(kwargs) or component(
        evidence("github.pages", "action", "actions/deploy-pages", "/" + WORKFLOW),
        evidence("github", "file", "config", "/.git/config")))
    answer = stack_recognition.run(manifest, registry({"id": "github.pages", "name": "GitHub Pages"}))
    [kwargs] = started
    assert ".git" in kwargs["skip_dirs"] and ".github" not in kwargs["skip_dirs"] + kwargs["ignore"]
    assert [(e["id"], [s["path"] for s in e["signs"]]) for e in answer["found"]] == [("github.pages", [WORKFLOW])]
    assert {"kind": "evidence_outside_snapshot", "count": 1, "paths": [".git/config"]} in answer["gaps"]


def test_the_real_tool_finds_the_technology_a_ci_workflow_declares(real_stack, tmp_path):
    """The loss of `kotlinconf` (`https://github.com/acaprino/daodan/tree/3e5513e9/benchmarks/stack-build-tools`): GitHub Pages, declared only by a workflow."""
    answer = recognized(tmp_path, {"README.md": "# app\n", WORKFLOW: PAGES})
    by_id = {e["id"]: e for e in answer["found"]}
    assert WORKFLOW in {s["path"] for s in by_id["github.pages"]["signs"]}
    assert WORKFLOW in {s["path"] for s in by_id["github.actions"]["signs"]}
    assert not any(s["path"].startswith(".git/") for e in answer["found"] for s in e["signs"])


def test_every_link_is_in_the_perimeter_by_its_path_even_to_a_file(tmp_path, started):
    manifest = snapshot_of(tmp_path, {"web/a.ts": "export {}\n", "private/.env": "KEY=1\n"})
    os.symlink("private/.env", tmp_path / "app/package.json")  # a link to a file, its name is no live folder's
    os.symlink("private", tmp_path / "app/web/shortcut")
    stack_recognition.run(manifest, REGISTRY)
    [(_, kwargs)] = started
    assert "package.json" in kwargs["ignore"] and "web/shortcut" in kwargs["ignore"]
    assert "package.json" not in kwargs["skip_dirs"] and "shortcut" not in kwargs["skip_dirs"]


def test_an_excluded_item_whose_path_is_not_text_is_ignored():
    header = {"excluded": [{"path": 5}, {"path": ["a"]}, {"path": None}, "x", {"path": "gen/"}]}
    assert stack_recognition._left_out(header) == ("gen/",)


# ---------------------------------------------------------------------------------------------- the record

def test_the_record_is_kept_beside_the_snapshot_and_names_the_build_tools_the_tool_found(tmp_path, monkeypatch):
    manifest = snapshot_of(tmp_path, {"api/requirements.txt": "redis\n", "Cargo.toml": "[package]\nname = 'a'\n"})
    cargo = {"id": "cargo", "name": "Cargo", "kind": "project", "category": "tool"}
    calls = []
    payload = component(evidence("cargo", "file", "Cargo.toml", "/Cargo.toml"), evidence("python", "file", "x", "/nowhere"),
                        evidence("redis", "package", "redis", "/api/requirements.txt"))
    monkeypatch.setattr(stack_analyser, "run", lambda root, **kwargs: calls.append(kwargs) or payload)
    record = stack_recognition.ensure(manifest, registry(cargo, PYTHON, REDIS))
    assert record["tools"] == ["cargo"]  # python's evidence is of no file of the snapshot
    assert stack_recognition.recorded(manifest) == record and stack_recognition.state(manifest, registry(cargo, PYTHON, REDIS)) == "fresh"
    stack_recognition.ensure(manifest, registry(cargo, PYTHON, REDIS))
    assert len(calls) == 1  # fresh: not run again
    assert stack_recognition.named(manifest, record["inventory_digest"]) == ["cargo"]
    assert stack_recognition.named(manifest, "another inventory") is None


def test_without_the_tool_no_build_tool_is_named_and_every_source_runs(tmp_path, monkeypatch):
    manifest = snapshot_of(tmp_path, {"Cargo.toml": "[package]\nname = 'a'\n"})

    def broken(project, **kwargs):
        raise container.Gap("no Node", "install it")

    monkeypatch.setattr(stack_analyser, "run", broken)
    record = stack_recognition.ensure(manifest, registry(PYTHON))
    assert record["tools"] is None and record["ran"] == []


def test_a_cached_negative_from_v1_is_replaced_with_the_grounded_extension(tmp_path, monkeypatch):
    manifest = inventory_of(tmp_path, {"main.py": "pass\n"})
    payload = component(evidence("python", "extension", ".py", "/"))
    monkeypatch.setattr(stack_analyser, "run", lambda *args, **kwargs: payload)
    catalog = registry(PYTHON)
    current = stack_recognition.ensure(manifest, catalog)
    old = {**current, "schema": "daodan/stack/v1", "found": [], "tools": []}
    stack_recognition.path(manifest).write_text(json.dumps(old), encoding="utf-8")
    assert stack_recognition.state(manifest, catalog) == "stale"
    assert stack_recognition.named(manifest, current["inventory_digest"]) is None
    refreshed = stack_recognition.ensure(manifest, catalog)
    assert refreshed["tools"] == ["python"]
    assert refreshed["found"][0]["signs"][0]["path"] == "main.py"


def test_the_real_tool_recognizes_the_python_ui_frameworks(real_stack, tmp_path):
    pyproject = (
        '[project]\nname = "ui-suite"\ndependencies = [\n'
        '  "customtkinter", "nicegui", "panel", "pywebview", "shiny", "textual", "toga", "wxPython"\n'
        ']\n'
    )
    answer = recognized(tmp_path, {"pyproject.toml": pyproject, "rxconfig.py": "import reflex as rx\n"})
    by_id = {e["id"]: e for e in answer["found"]}
    for ident in ("customtkinter", "nicegui", "panel", "pywebview", "reflex", "shiny", "textual", "toga", "wxpython"):
        assert ident in by_id, ident
        assert by_id[ident]["category"] == "framework"
        assert "subcategory" not in by_id[ident]


def test_refused_rejects_drive_relative_ignore_entries():
    assert stack_recognition._refused("ignore", "a:1") is True
    assert stack_recognition._refused("ignore", "C:foo") is True
    assert stack_recognition._refused("ignore", "gen/p,q") is False


def test_post_snapshot_symlinked_expected_file_fails_verification(tmp_path, monkeypatch):
    manifest = snapshot_of(tmp_path, {"api/requirements.txt": "redis==1\n", "api/other.txt": "redis==1\n"})
    target = tmp_path / "app/api/requirements.txt"
    target.unlink()
    try:
        os.symlink("other.txt", target)
    except (OSError, NotImplementedError):
        pytest.skip("symlink creation unavailable")
    calls = []
    monkeypatch.setattr(stack_analyser, "run", lambda *args, **kwargs: calls.append(args) or component())
    record = stack_recognition.run(manifest, registry(REDIS))
    assert calls == []
    assert record["ran"] == [] and record["found"] == []
    assert stack_recognition.tools(record) is None
    assert any(g.get("kind") == "checker_failed" and "source unavailable" in g.get("detail", "")
               for g in record["gaps"])


def test_excluded_declaration_does_not_count_as_evidence_malformed():
    item = {"type": "npm", "name": "demo", "path": "vendor/package.json", "source": "stack-analyser"}
    kept = {"type": "npm", "name": "real", "path": "package.json", "source": "stack-analyser"}
    packages = []
    _, gaps = stack_recognition.found(
        {"declarations": [item, kept], "evidence": [], "childs": []},
        {"entries": []}, {"package.json", "vendor/package.json"}, ("vendor",), packages=packages)
    assert packages == [{"ecosystem": "npm", "name": "real", "declared_in": "package.json"}]
    assert gaps == []


def test_found_ids_rejects_missing_or_empty_digest(tmp_path, monkeypatch):
    monkeypatch.setenv("DAODAN_SHARED_DIR", str(tmp_path / "cache"))
    manifest = tmp_path / "snapshot/manifest.sqlite"
    manifest.parent.mkdir()
    record = {
        "schema": stack_recognition.SCHEMA,
        "checkers": [{"checker": "stack-analyser", "state": "ran"}],
        "found": [{"id": "redis", "signs": [{"source": "stack-analyser", "strength": "declared"}]}],
    }
    stack_recognition._publish(manifest, record)
    assert stack_recognition.found_ids(manifest, None) is None
    assert stack_recognition.found_ids(manifest, "") is None



# ----------------------------------------- the snapshot records every file a rule of the release names by its name
# A rule of Stack Analyzer that names a file fires only when the snapshot hands it that file. The names are the
# release's own, in the register of step 1 (`daodan/formats/data/file-criteria.json`), never a list of Daodan's.
# The register itself is tested in `test_file_criteria.py`.

# One name each file-name expression of the release matches, with its folders where the expression reads them.
SAMPLES = {
    r"(?:^|\/)(?:\.devcontainer(?:\/[^/]+)?\/devcontainer\.json|(?<!\.devcontainer\/)\.devcontainer\.json)$":
        ".devcontainer/devcontainer.json",
    r"(?:^|\/)[^/]+\.xcodeproj\/project\.pbxproj$": "Shop.xcodeproj/project.pbxproj",
    r"(?:^|\/)\.config\/nextest\.toml$": ".config/nextest.toml",
    r"\.(?:cs|fs|vb)proj$": "Shop.fsproj",
    r"^(?:.+\.)?Caddyfile$": "shop.Caddyfile",
    r"^\.?justfile$": "JUSTFILE",
    r"^\.codesandbox\/ci\.json$": ".codesandbox/ci.json",
    r"^\.github\/dependabot\.ya?ml$": ".github/dependabot.yml",
    r"^\.mocharc\.(?:[cm]?js|jsonc?|ya?ml)$": ".mocharc.cjs",
    r"^cypress\.config\.(?:[cm]?[jt]s)$": "cypress.config.mts",
    r"^tsconfig(?:\.[\w-]+)*\.json$": "tsconfig.app.json",
}
# Manager candidates supplement the technology rules above. Each file must reach Mercury even if
# its contents never establish a declaration.
MANAGER_FILES = [
    ".mise.toml", "azure-pipelines.yml", "renovate.json5", "gradle/extra.toml", "helmfile.yaml",
    ".github/workflows/build.yml", "composer.json", ".buildkite/test.yml", ".circleci/config.yml",
    ".config/mise/conf.d/test.toml", ".copier-answers.yml", ".crow/test.yml", ".woodpecker/build.yaml",
    "project/Dependencies.scala", "src/main/features/app.json", "tasks/main.yml", "library.bzl",
    "web.container", "gradle/libs.versions.toml", "test.MODULE.bazel", "infra.bicep", "tool.cabal",
    "build.cake", "app.html", "test.main.kts", "app.pom.xml", "spec.typ", "Formula/cli.rb",
]


# Exercise every folder selector, including the root-only rule for SourceHut.
FOLDERS = {".builds", ".circleci", ".github", ".jekyll-cache", ".jenkins", ".lego", ".meteor", ".nango", ".sonarlint",
           ".storybook", ".teamcity", ".terraform", ".vercel", ".vitepress", ".vuepress", "concourse-ci"}


def test_the_snapshot_records_every_file_a_rule_of_the_release_names():
    """The loss of `tiny-rdm`, `geolibre` and `whisper-webui`: each holds an `nginx.conf` in a folder, nginx's rule names
    that file, and the snapshot did not record it, so the release never saw it and nothing said so."""
    from daodan.core.source_files import is_inventory_path

    asked = [criterion for criterion, consumers in register.CRITERIA.items() if register.SCANNER in consumers]
    expressions = {criterion for criterion in asked if register.is_expression(criterion)}
    # a new expression of the release needs its sample here, and the sample is a file the snapshot records
    assert {f"/{pattern}/" for pattern in SAMPLES} <= {criterion.rstrip("gimsuy") for criterion in expressions}
    # The walk reaches every sample: a dot folder an expression names is one the walk enters (`.codesandbox`).
    assert {part for sample in SAMPLES.values() for part in Path(sample).parts[:-1] if part.startswith(".")
            } <= register.READ_DOT_DIRECTORIES
    examples = [*SAMPLES.values(), *MANAGER_FILES, *READER_FILES, "..m", "..hs", "requirements/.txt", ".env.local.example", ".gemspec",
                ".swift", ".exs", ".tf", ".yaml", ".VCXPROJ", ".pyw", "app.MTS", "ci/.maestro/login.yaml", "docker-compose.override.yml",
                "api/pylock.dev.toml"]
    assert [criterion for criterion in expressions
            if not any(Path(sample) in register.Criteria([criterion]) for sample in examples)] == []
    for sample in ("docker/nginx.conf", "src/Orders.hs", *examples):
        assert is_inventory_path(Path("/work/shop") / sample), sample
    # a name is whole, and a kind nobody asks for stays out
    for name in ("shop/my-nginx.conf", "shop/nginx.conf.bak", "shop/photo.heic", "shop/dependabot.yml.orig",
                 "shop/redis.conf", "shop/Gemfile.lock.bak", "shop/requirements.pip.old", "shop/orders.pip"):
        assert not is_inventory_path(Path(name)), name


LOCK = "GEM\n  specs:\n    redis (5.1.0)\n\nDEPENDENCIES\n  redis\n"
PAGE = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter">\n'
READER_FILES = {
    "ruby/Gemfile.lock": LOCK, "gems/gems.locked": LOCK,
    "beam/mix.lock": '%{"phoenix": {:hex, :phoenix, "1.7.15", []}}\n',
    "ios/Package.resolved": '{"version":3,"pins":[{"identity":"firebase-ios-sdk","state":{"version":"10.1.0"}}]}',
    "app/pubspec.lock": 'packages:\n  test: {source: hosted, dependency: direct dev, version: "1.25.0"}\n',
    "lib/plugins.sbt": 'libraryDependencies += "org.example" % "shop" % "1.0"\n',
    "api/requirements-dev.pip": "fastapi==0.99.0\n",
    "math/sale.m": "function sale()\nend\n", "mobile/cart.m": "@interface Cart\n@end\n",
    "ops/Dockerfile.dev": "FROM redis:7\n", "ops/Containerfile.ci": "FROM nginx:1\n",
    "ops/shop.DOCKERFILE": "FROM postgres:15\n",
    "pages/home.gohtml": PAGE, "templates/shop.TMPL": PAGE, "web/shop.jinja2": PAGE,
}


# Each folder with one file of its own kind, which no other criterion asks for: a Meteor project whose `.meteor/` holds only
# `packages` was no Meteor project to Daodan.
FOLDER_FILES = {f"{folder}/{name}": "shop\n" for folder, name in {
    **dict.fromkeys(FOLDERS, "notes"), ".meteor": "packages", ".github": "CODEOWNERS", ".sonarlint": "shop.slconfig"}.items()}
# Files a rule knows by their name, which Git calls binary. One is alone in its folder.
BINARY_FILES = {"api/bun.lockb": "\0bun", "db/schema.sqlite": "SQLite format 3\0"}


def test_reader_and_folder_inputs_reach_the_scanner_intact(tmp_path, monkeypatch):
    wanted = {**READER_FILES, **FOLDER_FILES, **BINARY_FILES,
              "vendor/api/Dockerfile.dev": "FROM redis\n", "api/.sbt": "\n", "api/pylock.dev.toml": 'lock-version = "1.0"\n'}
    refused = {"docs/Dockerfile.dev": "FROM nginx\n", ".other/config.yml": "no\n",
               ".daodan/config.yml": "no\n", "api/photo.heic": "no\n", "api/bin.m": "a\0b"}
    manifest = inventory_of(tmp_path, wanted | refused)
    received = {}

    def scan(project, **kwargs):
        received.update({p.relative_to(project).as_posix(): p.read_bytes()
                         for p in project.rglob("*") if p.is_file()})
        return component()

    monkeypatch.setattr(stack_analyser, "run", scan)
    assert stack_recognition.run(manifest, REGISTRY)["ran"] == ["stack-analyser"]
    assert received == {name: content.encode() for name, content in wanted.items()}


def sites(payload):
    """Each sign and declaration of the scanner's answer, with its path. `benchmarks/stack-coverage/folders.py` counts
    them on real projects."""
    found, pending = set(), [payload]
    while pending:
        component = pending.pop()
        pending.extend(component["childs"])
        for key in ("evidence", "declarations"):
            found.update((row["path"].lstrip("/"), json.dumps(row, sort_keys=True)) for row in component.get(key, ()))
    return found


def test_the_real_scanner_reads_the_same_files_through_the_inventory(real_stack, tmp_path, monkeypatch):
    """Compare the release alone on a controlled fixture with the same release inside Daodan, before sign placement. What
    the second loses is counted too: only what Daodan leaves out on purpose."""
    left_out = {"docs/Dockerfile.dev": "FROM nginx:1\n", ".other/Dockerfile.dev": "FROM nginx:1\n"}
    managed = {"app/.node-version": "22.1.0", "ops/Chart.yaml": "name: example",
               "app/pnpm-lock.yaml": "lockfileVersion: '9.0'\nimporters: {}",
               "api/uv.lock": """version = 1
[[package]]
name = "shop"
version = "1"
source = { virtual = "." }
dependencies = [{ name = "api", extra = ["export"] }]
[[package]]
name = "api"
version = "1"
source = { registry = "https://pypi.org/simple" }
[package.optional-dependencies]
export = [{ name = "writer", marker = "sys_platform == 'linux'" }]
[[package]]
name = "writer"
version = "1"
source = { registry = "https://pypi.org/simple" }
""",
               "shop/package.json": '{"devDependencies":{"runner":"1"}}',
               "shop/yarn.lock": ('# yarn lockfile v1\n\n"runner@1":\n  version "1.0.0"\n'
                                  '  resolved "https://registry.yarnpkg.com/runner/-/runner-1.0.0.tgz"\n'
                                  '  dependencies:\n    helper "2"\n\n"helper@2":\n  version "2.0.0"\n'
                                  '  resolved "https://registry.yarnpkg.com/helper/-/helper-2.0.0.tgz"\n'),
               "app/Chart.yaml.old": "name: ignored"}
    manifest = inventory_of(tmp_path, READER_FILES | FOLDER_FILES | BINARY_FILES | left_out | managed)
    run = stack_analyser.run
    direct = run(tmp_path / "app", skip_dirs=(".git",))
    staged = {}

    def scan(project, **kwargs):
        staged.update(run(project, **kwargs))
        return staged

    monkeypatch.setattr(stack_analyser, "run", scan)
    answer = stack_recognition.run(manifest)
    assert answer["ran"] == ["stack-analyser"], answer["gaps"]

    for source in (direct, staged):
        candidates = {row["path"]: row["managers"] for row in source["managerFiles"]}
        assert candidates["ops/Chart.yaml"] == ["helmv3"]
        assert "app/Chart.yaml.old" not in candidates
        assert {"path": "app/.node-version", "tool": "node", "version": "22.1.0"} in source["toolchains"]
        assert any(lock["path"] == "app/pnpm-lock.yaml" for lock in source["nodeLocks"])
        [uv] = [lock for lock in source["lockfiles"] if lock["path"] == "api/uv.lock"]
        assert uv["extraComplete"] == [True] and uv["roots"] == [[0, "prod"], [2, "prod"]]
        assert uv["markers"] == ["sys_platform == 'linux'"]
        assert uv["conditional"] == [[2, 1, 0]]
        [yarn] = [lock for lock in source["nodeLocks"] if lock["path"] == "shop/yarn.lock"]
        assert yarn["roots"] == [{"from": ".", "group": "devDependencies", "name": "runner", "to": "runner@1.0.0"}]
        assert yarn["edges"] == [{"from": "runner@1.0.0", "group": "dependencies", "name": "helper", "to": "helper@2.0.0"}]
    assert not left_out.keys() & candidates.keys()
    alone, inside = sites(direct), sites(staged)
    assert (set(READER_FILES) | set(BINARY_FILES) | set(left_out) | FOLDERS) - {path for path, _ in alone} == set()
    assert {path for path, _ in alone - inside} == set(left_out)
    assert inside - alone == set()
    placed = {sign["path"] for entry in answer["found"] for sign in entry["signs"] if sign["sign"] == "folder"}
    assert placed == set(FOLDER_FILES)
    assert not [gap for gap in answer["gaps"] if gap["kind"] == "evidence_outside_snapshot"]


def test_folder_evidence_uses_the_first_verified_descendant_without_declaring_its_module():
    assert stack_recognition.STACK_FOLDERS >= FOLDERS  # and the folders only a reader opens
    assert {name for name in FOLDERS if name.startswith(".")} <= register.READ_DOT_DIRECTORIES
    assert not {".git", ".daodan"} & register.READ_DOT_DIRECTORIES
    item = evidence("circleci", "file", ".circleci", "/shop/.circleci")
    files = {"shop/.circleci/a.yml", "shop/.circleci/b/config.yml", "shop/.circleci/z.yml", ".circleci/config.yml"}
    found, gaps = stack_recognition.found(component(item, item), service_registry.load(), files, ("shop/.circleci/a.yml",))
    assert not gaps
    [entry] = found
    assert entry["id"] == "circleci"
    assert entry["signs"] == [{"sign": "folder", "value": "shop/.circleci", "path": "shop/.circleci/b/config.yml",
                               "line": None, "source": "stack-analyser", "strength": "mentioned"}]
    assert not technologies.module_declaration(entry["signs"][0])
    assert stack_recognition.ids({"found": found, "checkers": [{"checker": "stack-analyser", "state": "ran"}]}) == []


def test_folder_evidence_keeps_distinct_ancestors_of_the_same_file(tmp_path, monkeypatch):
    child = ".github/shop/.github/workflows/ci.yml"
    manifest = snapshot_of(tmp_path, {child: "{}\n"})
    payload = component(evidence("github", "file", ".github", "/.github"),
                        evidence("github", "file", ".github", "/.github/shop/.github"))
    monkeypatch.setattr(stack_analyser, "run", lambda *args, **kwargs: payload)
    record = technologies.derive(manifest, service_registry.load(), {"packages": [], "excluded": []})
    assert record["technologies"] == []
    [entry] = record["mentioned"]
    assert entry["id"] == "github"
    assert [(s["value"], s["path"]) for s in entry["signs"]] == [(".github", child), (".github/shop/.github", child)]


@pytest.mark.parametrize("change", [
    {"kind": "source"}, {"value": ".github"}, {"line": 1}, {"source": "another"},
    {"path": "/.other", "value": ".other"}, {"path": "/../.circleci"}, {"path": "//.circleci"}, {},
])
def test_folder_evidence_cannot_borrow_another_path_or_an_excluded_file(change):
    item = evidence("circleci", "file", ".circleci", "/.circleci") | change
    files = {".other/config.yml", ".circleci-old/config.yml", "sub/.circleci/config.yml", ".circleci/private/a.yml"}
    if change:
        files.add(".circleci/config.yml")
    found, gaps = stack_recognition.found(component(item), service_registry.load(), files, (".circleci/private/",))
    assert not found
    assert gaps == [{"kind": "evidence_outside_snapshot", "count": 1, "paths": [item["path"][1:]]}]


def test_folder_evidence_does_not_replace_an_exact_file_match():
    item = evidence("concourseci", "file", "concourse-ci", "/concourse-ci")
    found, gaps = stack_recognition.found(component(item), registry({"id": "concourseci"}), {"concourse-ci"}, ())
    assert not gaps
    [sign] = found[0]["signs"]
    assert sign["sign"] == "file" and sign["strength"] == "declared"


def test_the_register_holds_what_the_release_asks_for(real_stack):
    held = json.loads(register.CRITERIA_PATH.read_text(encoding="utf-8"))
    assert criteria.check(held, inventory=stack_analyser.inventory_catalogue()) == []


def test_the_real_tool_finds_the_technology_of_every_file_its_rules_name(real_stack, tmp_path):
    """Every literal file name and every extension of the release's catalogue, each in a folder of its own: the
    technology is found with a declared sign on that very file."""
    files, wanted = {"README.md": "# shop\n"}, {}
    for rule in stack_analyser.catalogue():
        named = rule["files"] if isinstance(rule.get("files"), list) else []
        for number, name in enumerate(named):
            if not name.endswith("/") and (rule["tech"], name) != ("sourcehut", ".build.yml"):
                wanted[f"named/{rule['tech']}.{number}/{name}"] = rule["tech"], "file"
        for number, suffix in enumerate(rule.get("extensions") or ()):
            wanted[f"suffix/{rule['tech']}.{number}/orders{suffix}"] = rule["tech"], "extension"
    wanted[".build.yml"] = "sourcehut", "file"  # the one name the release reads at the root of the project only
    assert len(wanted) > 300
    answer = recognized(tmp_path, files | dict.fromkeys(wanted, "\n"))
    signs = {(found["id"], sign["sign"], sign["path"]) for found in answer["found"] for sign in found["signs"]
             if sign["strength"] == "declared"}
    assert sorted(rel for rel, (tech, sign) in wanted.items() if (tech, sign, rel) not in signs) == []
    assert not [gap for gap in answer["gaps"] if gap["kind"] == "evidence_outside_snapshot"]


def test_the_real_tool_declares_a_file_beside_a_folder_of_the_same_rule(real_stack, tmp_path):
    """The loss of a Terraform project outside Git: `.terraform/` comes before `main.tf` in the listing, and its name alone
    is a mention. Every rule of the release that names a folder, with each file it names and each extension beside it."""
    files, wanted = {}, {}
    for rule in stack_analyser.catalogue():
        named = rule["files"] if isinstance(rule.get("files"), list) else []
        beside = [(name, "file") for name in named if not name.endswith("/") and f"{name}/" not in named]
        beside += [(f"orders{suffix}", "extension") for suffix in rule.get("extensions") or ()]
        for folder in (name for name in named if name.endswith("/")):
            for number, (name, sign) in enumerate(beside):
                home = "" if rule["tech"] == "sourcehut" else f"{rule['tech']}.{number}/"  # read at the root alone
                files |= {f"{home}{folder}notes": "shop\n", f"{home}{name}": "\n"}
                wanted[f"{home}{name}"] = rule["tech"], sign
    assert {"terraform", "vercel", "nango", "circleci"} <= {tech for tech, _ in wanted.values()}
    answer = recognized(tmp_path, files)
    signs = {(found["id"], sign["sign"], sign["path"]) for found in answer["found"] for sign in found["signs"]
             if sign["strength"] == "declared"}
    assert sorted(rel for rel, (tech, sign) in wanted.items() if (tech, sign, rel) not in signs) == []


def test_the_real_tool_finds_the_technology_of_every_file_name_expression(real_stack, tmp_path):
    """One file per file-name expression of the release, where the expression reads its folders: a declared sign on it."""
    wanted = {}
    for rule in stack_analyser.catalogue():
        if isinstance(rule.get("files"), dict):
            wanted[SAMPLES[rule["files"]["pattern"]]] = rule["tech"]
    assert len(wanted) == len(SAMPLES)
    answer = recognized(tmp_path, {"README.md": "# shop\n"} | dict.fromkeys(wanted, "{}\n"))
    signs = {(found["id"], sign["path"]) for found in answer["found"] for sign in found["signs"]
             if sign["strength"] == "declared"}
    assert sorted(rel for rel, tech in wanted.items() if (tech, rel) not in signs) == []

