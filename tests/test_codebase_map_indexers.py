"""The indexer runs of `indexers/python.py`, with a fake indexer and fake downloads: no
network, no toolchain, no project code. Every program an `index()` starts is the stand-in `Fake`; every URL is
the stand-in `Web`. The committed indexes of `fixtures/code-graph/` are what the fake indexer writes.
scip-typescript, scip-go and rust-analyzer run only in a container: their runs are in
`test_codebase_map_indexers_ts_py.py`, `test_codebase_map_indexers_go.py` and `test_codebase_map_indexers_rust.py`.

    python -B -m pytest -q -p no:cacheprovider tests/test_codebase_map_indexers.py
"""
from __future__ import annotations

import collections
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.error
import zipfile
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent / "daodan/core"
from daodan.core import code_graph  # noqa: E402
from daodan.core import resolve_edges as rx  # noqa: E402
from daodan.core import engine_tools  # noqa: E402
from daodan.core.indexers import go, python, runtime, typescript  # noqa: E402

FIXTURES = HERE / "fixtures/code-graph"
GB = 2**30
MODULES = {"python": python}  # Go's and Rust's run only in a container: their own suites
LANGUAGES = {"go": ("go",), "rust": ("rust",), "python": ("python",)}
NPM = {"python": "@sourcegraph/scip-python"}
MANIFESTS = ("go.mod", "go.sum", "Cargo.toml", "Cargo.lock", "package.json", "tsconfig.json", "pyproject.toml")


class Fake:
    """Every program an `index()` starts. An indexer run (`--output`) writes `index` there (the first run; an
    empty index after) and exits with `code` and `stderr`; each run and `go mod download` also writes where a real tool writes, beside the manifests of
    its working directory; `go install` and `npm install` leave their tool where the install expects it."""

    def __init__(self, index: Path | None = None, code: int = 0, stderr: str = ""):
        self.index, self.code, self.stderr = index, code, stderr
        self.calls: list[tuple[list[str], str | None]] = []
        self.envs: list[dict] = []  # each call's environment, in the order of `calls`

    def __call__(self, command, *args, **kwargs):
        command = [str(part) for part in command]
        if len(command) > 4 and command[0] == sys.executable and command[1:3] == ["-I", "-c"]:
            command = command[4:]  # code_graph.measured's memory probe
        cwd, env = kwargs.get("cwd"), kwargs.get("env") or {}
        self.calls.append((command, str(cwd) if cwd else None))
        self.envs.append(kwargs.get("env"))
        done = subprocess.CompletedProcess(command, 0, "", "")
        if "--version" in command:
            done.stdout = "tool 0.0.0-test\n"
        elif "install" in command and "--prefix" in command:
            package = command[-1].rsplit("@", 1)[0]
            root = Path(command[command.index("--prefix") + 1]) / "node_modules" / package
            root.mkdir(parents=True)
            (root / "package.json").write_text(json.dumps({"bin": {package.rsplit("/", 1)[-1]: "main.js"}}),
                                               encoding="utf-8")
            (root / "main.js").write_text("// the indexer", encoding="utf-8")
        elif command[1:2] == ["install"] and env.get("GOBIN"):
            Path(env["GOBIN"], rx.executable_name("scip-go")).write_text("fake", encoding="utf-8")
        elif any(part == "--output" or part.startswith("--output=") for part in command):
            at = next(i for i, part in enumerate(command) if part.startswith("--output"))
            output = Path(command[at].split("=", 1)[1] if "=" in command[at] else command[at + 1])
            self._write(cwd)
            if self.code == 0 and self.index is not None:
                # The fixture's index from the first run, an empty one from a nested module's or crate's.
                output.write_bytes(b"" if len(self.runs()) > 1 else self.index.read_bytes())
            done.returncode, done.stderr = self.code, self.stderr
        elif command[1:3] == ["mod", "download"]:
            self._write(cwd)
        return done

    @staticmethod
    def _write(cwd) -> None:
        if cwd is None:
            return
        here = Path(cwd)
        (here / "written-by-the-indexer").write_text("x", encoding="utf-8")
        for name in MANIFESTS:
            if (here / name).is_file():
                with (here / name).open("a", encoding="utf-8") as handle:
                    handle.write("\n")

    def runs(self) -> list[tuple[list[str], str | None]]:
        return [(command, cwd) for command, cwd in self.calls
                if any(part.startswith("--output") for part in command)]


class Web:
    """Every URL: what `pages` holds, a refused connection otherwise; `asked` lists what was opened."""

    def __init__(self, pages: dict[str, bytes] | None = None):
        self.pages, self.asked = dict(pages or {}), []

    def __call__(self, url: str, timeout: float):
        self.asked.append(url)
        if url not in self.pages:
            raise urllib.error.URLError("no network in this test")
        return io.BytesIO(self.pages[url])


@pytest.fixture
def sandbox(tmp_path, monkeypatch):
    """The shared directory, temporary directories, memory and disk of a test; programs and URLs are fakes."""
    cache = tmp_path / "cache"
    temp = tmp_path / "temp"
    temp.mkdir()
    monkeypatch.setattr(rx, "shared_cache_dir", lambda: cache)
    monkeypatch.setattr(engine_tools, "shared_cache_dir", lambda: cache)
    monkeypatch.setattr(tempfile, "tempdir", str(temp))
    monkeypatch.setattr(rx, "free_memory", lambda: 64 * GB)
    usage = collections.namedtuple("usage", "total used free")
    monkeypatch.setattr(shutil, "disk_usage", lambda path: usage(500 * GB, 400 * GB, 100 * GB))
    monkeypatch.setattr("time.sleep", lambda seconds: None)
    fake, web = Fake(), Web()
    monkeypatch.setattr(subprocess, "run", lambda *args, **kwargs: fake(*args, **kwargs))
    monkeypatch.setattr(rx, "open_url", lambda url, timeout: web(url, timeout))
    monkeypatch.setattr(engine_tools, "open_url", lambda url, timeout: web(url, timeout))
    monkeypatch.setattr(runtime, "NODE_SHA256", dict(runtime.NODE_SHA256))
    return {"root": tmp_path, "cache": cache, "temp": temp, "fake": fake, "web": web, "monkeypatch": monkeypatch}


def _installed(home: Path, files: dict[str, str] = ()) -> None:
    home.mkdir(parents=True, exist_ok=True)
    for rel, text in dict(files).items():
        (home / rel).parent.mkdir(parents=True, exist_ok=True)
        (home / rel).write_text(text, encoding="utf-8")
    (home / ".installed").write_text("test", encoding="utf-8")


def _tools(project: Path, which: str) -> None:
    """Everything `which` needs already in the shared directory, so nothing is downloaded."""
    if which == "go":
        go_bin = rx.shared_engine_dir("go") / rx.GO_VERSION / "go" / "bin" / rx.executable_name("go")
        go_bin.parent.mkdir(parents=True)
        go_bin.write_text("fake", encoding="utf-8")
        _installed(rx.shared_engine_dir("scip-go") / go.VERSION, {rx.executable_name("scip-go"): "fake"})
    else:
        home = rx.shared_engine_dir("node") / runtime.NODE_VERSION
        _installed(home)
        directory = runtime.node_directory(home)
        directory.mkdir(parents=True, exist_ok=True)
        (directory / rx.executable_name("node")).write_text("fake", encoding="utf-8")
        (directory / rx.executable_name("node")).chmod(0o755)
        if which == "python":  # Daodan's uv, which builds the environment
            _installed(rx.shared_engine_dir("uv") / engine_tools.UV_VERSION, {rx.executable_name("uv"): "fake"})
        package, module = NPM[which], MODULES[which]
        bin_name = package.rsplit("/", 1)[-1]
        _installed(rx.shared_engine_dir(bin_name) / module.VERSION,
                   {f"node_modules/{package}/package.json": json.dumps({"bin": {bin_name: "main.js"}}),
                    f"node_modules/{package}/main.js": "// the indexer"})


def _project(sandbox, which: str) -> Path:
    """A copy of the fixture's sources, without its index."""
    project = sandbox["root"] / "project" / which
    shutil.copytree(FIXTURES / which, project, ignore=shutil.ignore_patterns("index.scip", "expected.json"))
    return project


def _hashes(root: Path) -> dict[str, str]:
    """Every path under `root`, links never entered, with its content's digest."""
    out = {}
    for current, directories, files in os.walk(root):
        for name in directories:
            out[Path(current, name).relative_to(root).as_posix() + "/"] = "directory"
        for name in files:
            path = Path(current, name)
            out[path.relative_to(root).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    return out


class Stub:
    """What `code_graph.build` asks of a snapshot, for an index's own documents: no reference, no declaration."""

    def __init__(self, index: code_graph.Index, language: str):
        documents = sorted(index.documents)
        self.languages = {rel: language for rel in documents}
        self.rel, self.checkout, self.inventory = {}, {rel: rel for rel in documents}, documents

    def references(self, language):
        return iter(())

    def grade(self, rel, line, column):
        return "value", "variable"

    def function_at(self, rel, line, column):
        return None


def _graphs(root: Path, indexes: list, languages: tuple, indexer: dict) -> dict:
    index = code_graph.Index(root)
    for path, prefix in indexes:
        index.load(Path(path), prefix)
    return {language: code_graph.build(index, Stub(index, language), language, {}, indexer)[0]
            for language in languages}


def _container_python(sandbox, box):
    """Wire `container.find_engine`, `container.run_in_container`, and `preparation.fetched` for container-only Python tests."""
    from daodan.core import container
    from daodan.core import preparation
    fetched = []

    def fake_fetch(url, digest, name):
        fetched.append(name)
        target = sandbox["root"] / "fetched" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(b"fake")
        return target

    sandbox["fetched"] = fetched
    sandbox["monkeypatch"].setattr(container, "find_engine", lambda: container.Engine("fake", ("x",)))
    sandbox["monkeypatch"].setattr(container, "run_in_container", box)
    sandbox["monkeypatch"].setattr(preparation, "fetched", fake_fetch)
    return box


@pytest.mark.parametrize("which", sorted(MODULES))
def test_a_run_writes_nothing_in_the_project_removes_its_mirror_and_feeds_the_graph(sandbox, which):
    project = _project(sandbox, which)
    box = _container_python(sandbox, Box(FIXTURES / which / "index.scip"))
    before = _hashes(project)
    result = MODULES[which].index(project, sandbox["root"] / "work")
    assert "state" not in result, result.get("reason")
    assert _hashes(project) == before
    assert sandbox["fake"].calls == []  # nothing ran on the host
    assert len(box.asked) == 1
    assert [prefix for _path, prefix in result["indexes"]][0] == ""
    built = _graphs(project, result["indexes"], LANGUAGES[which], result["indexer"])
    expected = _graphs(project, [(FIXTURES / which / "index.scip", "")], LANGUAGES[which], result["indexer"])
    for language in LANGUAGES[which]:
        assert built[language]["edges"] == expected[language]["edges"]
        assert built[language]["files"] == expected[language]["files"]
        assert built[language]["indexer"]["name"] == "scip-python"
    assert any(built[language]["edges"] for language in LANGUAGES[which])


def _node_release(digest: str | None = None, platform: str | None = None) -> dict[str, bytes]:
    """Node's synthetic archive for this platform (or `platform`), pinning `digest` (or its real sha256) in
    `runtime.NODE_SHA256`."""
    windows = platform is None and os.name == "nt"
    platform = runtime.NODE_PLATFORMS[platform or rx._platform()]
    top = f"node-{runtime.NODE_VERSION}-{platform}"
    buffer = io.BytesIO()
    if windows:
        asset = f"{top}.zip"
        with zipfile.ZipFile(buffer, "w") as bundle:
            bundle.writestr(f"{top}/node.exe", "fake")
    else:
        asset = f"{top}.tar.gz"
        with tarfile.open(fileobj=buffer, mode="w:gz") as bundle:
            data = b"fake"
            member = tarfile.TarInfo(f"{top}/bin/node")
            member.size = len(data)
            bundle.addfile(member, io.BytesIO(data))
    archive = buffer.getvalue()
    base = f"https://nodejs.org/dist/{runtime.NODE_VERSION}/"
    runtime.NODE_SHA256[asset] = digest or hashlib.sha256(archive).hexdigest()
    return {base + asset: archive}


def test_node_installs_from_its_release_checked_against_shasums256(sandbox, capsys):
    project = _project(sandbox, "python")
    sandbox["web"].pages.update(_node_release())
    directory = runtime.node(project)
    script = runtime.npm_package(project, directory, "@sourcegraph/scip-python", python.VERSION)
    assert script.is_file()
    assert not any("SHASUMS256" in url for url in sandbox["web"].asked)
    out = capsys.readouterr().out
    assert f"installing node {runtime.NODE_VERSION} into" in out
    assert f"installing scip-python {python.VERSION} into" in out


def test_a_wrong_checksum_is_refused(sandbox):
    project = _project(sandbox, "python")
    sandbox["web"].pages.update(_node_release(digest="f" * 64))
    with pytest.raises(runtime.Unavailable) as raised:
        runtime.node(project)
    assert "checksum mismatch" in raised.value.reason and "nodejs.org" in raised.value.install
    assert not (rx.shared_engine_dir("node") / runtime.NODE_VERSION / ".installed").exists()
    assert sandbox["fake"].runs() == []


def test_a_download_that_cannot_happen_is_unavailable_with_its_cause(sandbox):
    project = _project(sandbox, "python")
    with pytest.raises(runtime.Unavailable) as raised:
        runtime.node(project)
    assert raised.value.reason.startswith(f"Node {runtime.NODE_VERSION} could not be downloaded")
    assert "no network in this test" in raised.value.reason
    assert raised.value.install.startswith("check the network")
    assert sandbox["fake"].runs() == []


def test_an_install_that_crashes_states_the_first_line_of_its_error(sandbox):
    project = _project(sandbox, "python")
    _tools(project, "python")
    shutil.rmtree(rx.shared_engine_dir("scip-python"))
    trace = "fatal error: out of memory\n" + "runtime.frame()\n\truntime/malloc.go:2141\n" * 60 + "runtime.rt0_go()\n"
    fake = sandbox["fake"]

    def crashing(command, *args, **kwargs):
        if {"install", "--prefix"} <= {str(part) for part in command}:  # npm's, of the indexer
            raise subprocess.CalledProcessError(2, command, "", trace)
        return fake(command, *args, **kwargs)

    sandbox["monkeypatch"].setattr(subprocess, "run", crashing)
    directory = runtime.node(project)
    with pytest.raises(runtime.Unavailable) as raised:
        runtime.npm_package(project, directory, "@sourcegraph/scip-python", python.VERSION)
    assert "(exit code 2)" in raised.value.reason
    assert "fatal error: out of memory" in raised.value.reason and raised.value.reason.endswith("runtime.rt0_go()")
    assert len(raised.value.reason) < 1200


def test_a_long_failure_keeps_the_cause_it_states_first(sandbox):
    project = _project(sandbox, "python")
    stderr = ("SyntaxError: Invalid regular expression: /\\/g: \\ at end of pattern\n"
              + "    at r (dist/webpack/bootstrap:19:32)\n" * 50 + "Node.js v22.23.4\n")
    _container_python(sandbox, Box(index=None, exit_code=1, execute_log=stderr))
    result = python.index(project, sandbox["root"] / "work")
    assert result["state"] == "failed"
    assert "SyntaxError: Invalid regular expression" in result["reason"] or "Node.js v22.23.4" in result["reason"]
    assert len(result["reason"]) < 1200


def test_python_names_its_project_by_a_constant_version_and_runs_no_git(sandbox):
    project = _project(sandbox, "python")
    box = _container_python(sandbox, Box(FIXTURES / "python/index.scip"))
    result = python.index(project, sandbox["root"] / "work")
    assert "state" not in result, result.get("reason")
    assert box.asked[0]["command"][-2] == "_" and result["runs"][0]["project"][1] == "_"
    assert sandbox["fake"].calls == []


SRC_LAYOUT = {"executionEnvironments": [{"root": "src"}, {"root": ".", "extraPaths": ["src"]}]}
LAYOUTS = {
    # No unit given: the whole checkout is one, here in a `src` layout.
    "root": ({"pyproject.toml": '[project]\nname = "app"\n', "src/app/__init__.py": "", "tests/test_app.py": ""},
             None, {"": ("app", SRC_LAYOUT)}),
    # Two units given: a run each, with its prefix; a given name wins over the manifest's; the nested
    # `svc/inner` and the folder outside both (`tools`) have no run of their own.
    "nested": ({"svc/pyproject.toml": '[project]\nname = "svc-api"\n', "svc/api/__init__.py": "",
                "svc/inner/requirements.txt": "attrs\n", "lib/requirements.txt": "attrs\n",
                "lib/src/pkg/__init__.py": "", "tools/x.py": "print(1)\n"},
               [{"root": "lib", "name": "lib-tools"}, {"root": "svc"}],
               {"lib": ("lib-tools", SRC_LAYOUT), "svc": ("svc-api", None)}),
}


def _layout(sandbox, layout: str) -> Path:
    project = sandbox["root"] / "project" / layout
    for rel, text in LAYOUTS[layout][0].items():
        (project / rel).parent.mkdir(parents=True, exist_ok=True)
        (project / rel).write_text(text, encoding="utf-8")
    return project


@pytest.mark.parametrize("layout", sorted(LAYOUTS))
def test_each_given_python_project_is_a_run_of_its_own(sandbox, layout):
    project = _layout(sandbox, layout)
    _files, units, expected = LAYOUTS[layout]
    box = _container_python(sandbox, Box(FIXTURES / "python/index.scip"))
    before = _hashes(project)
    result = python.index(project, sandbox["root"] / "work", environment=_environment(sandbox["root"]), units=units)
    assert "state" not in result, result.get("reason")
    runs = result["runs"]
    assert {run["prefix"]: (run["project"][0], run["pyrightconfig"]) for run in runs} == expected
    assert all(run["project"][1] == "_" and run["packages"] == {"pkg": "1.0"} for run in runs)
    assert [prefix for _path, prefix in result["indexes"]] == list(expected)
    assert len(box.asked) == len(expected)
    assert sandbox["fake"].calls == []
    assert _hashes(project) == before


def test_in_a_container_each_given_python_project_is_a_run_of_its_own(sandbox):
    project = _layout(sandbox, "nested")
    box = _container_python(sandbox, Box(FIXTURES / "python/index.scip"))
    result = python.index(project, sandbox["root"] / "work", environment=_environment(sandbox["root"]),
                          units=LAYOUTS["nested"][1])
    assert "state" not in result, result.get("reason")
    assert [asked["command"][-3:] for asked in box.asked] == [["lib-tools", "_", "lib"], ["svc-api", "_", "svc"]]
    assert [prefix for _path, prefix in result["indexes"]] == ["lib", "svc"]
    assert f"{python.IN}/pyrightconfig.json" in box.asked[0]["inputs"]  # lib's `src` layout
    assert f"{python.IN}/pyrightconfig.json" not in box.asked[1]["inputs"]


class Box:
    """`container.run_in_container`: with `gap`, no engine answers; else it asks for the inputs, as a run does
    once an engine answers, and brings back `index` with an execution log."""

    def __init__(self, index: Path | None = None, gap: tuple[str, str] | None = None, peak: int = 400 * 2**20,
                 exit_code: int = 0, execute_log: str = "indexing\n", prepare_log: str = "",
                 env_meta: dict | None = None):
        self.index, self.gap, self.peak, self.asked = index, gap, peak, []
        self.exit_code, self.execute_log, self.prepare_log, self.env_meta = exit_code, execute_log, prepare_log, env_meta

    def __call__(self, project, command, **options):
        self.asked.append({"project": Path(project), "command": command, **options})
        if self.gap:
            return {"state": "gap", "cause": self.gap[0], "remedy": self.gap[1], "outputs": []}
        inputs = options["inputs"]() if callable(options["inputs"]) else options["inputs"]
        self.asked[-1]["inputs"] = inputs
        out = Path(options["out_dir"])
        (out / "out").mkdir(parents=True, exist_ok=True)
        if self.prepare_log:
            (out / "prepare.log").write_text(self.prepare_log, encoding="utf-8")
        if self.index is not None and self.exit_code == 0:
            shutil.copyfile(self.index, out / "out/index.scip")
        if self.env_meta is not None:
            (out / "out/env-meta.json").write_text(json.dumps(self.env_meta), encoding="utf-8")
        (out / "execute.log").write_text(f"{self.execute_log}DAODAN_PEAK {self.peak}\n", encoding="utf-8")
        (out / "container-runs.jsonl").write_text(json.dumps({"phase": "execute", "duration_seconds": 12.5}) + "\n",
                                                   encoding="utf-8")
        return {"state": "done", "exit_code": self.exit_code,
                "outputs": ["out/index.scip"] if self.index is not None and self.exit_code == 0 else [],
                "engine": "test"}


def _environment(root: Path) -> Path:
    """A Windows virtual environment with one package, `pkg` 1.0."""
    site = root / "env/Lib/site-packages"
    (site / "pkg").mkdir(parents=True)
    (site / "pkg/__init__.py").write_text("def f():\n    return 1\n", encoding="utf-8")
    (site / "pkg/__pycache__").mkdir()
    (site / "pkg/__pycache__/__init__.cpython-313.pyc").write_bytes(b"\0")
    info = site / "pkg-1.0.dist-info"
    info.mkdir()
    (info / "METADATA").write_text("Metadata-Version: 2.1\nName: pkg\nVersion: 1.0\n", encoding="utf-8")
    (info / "RECORD").write_text("pkg/__init__.py,,\npkg-1.0.dist-info/METADATA,,\n", encoding="utf-8")
    return root / "env"


def test_where_scip_python_cannot_start_it_runs_in_a_container_over_the_host_environment(sandbox):
    from daodan.core import preparation
    project = _project(sandbox, "python")
    box = _container_python(sandbox, Box(FIXTURES / "python/index.scip"))
    before = _hashes(project)
    work = sandbox["root"] / "work"
    result = python.index(project, work, environment=_environment(sandbox["root"]))
    assert "state" not in result, result.get("reason")
    assert _hashes(project) == before and sandbox["fake"].calls == []  # nothing ran on the host
    asked = box.asked[0]
    assert asked["project"] == project and asked["image"] == python.IMAGE and asked["outputs"] == ["/daodan/out"]
    assert asked["command"][:2] == ["bash", "-c"] and asked["command"][-3:] == [result["runs"][0]["project"][0], "_", ""]
    inputs = asked["inputs"]
    assert f"{preparation.IN}/node.tar.gz" in inputs
    assert json.loads(Path(inputs[f"{preparation.IN}/environment.json"]).read_text(encoding="utf-8")) == [
        {"name": "pkg", "version": "1.0", "files": ["pkg/__init__.py", "pkg-1.0.dist-info/METADATA"]}]
    assert f"{preparation.STATE}/env/pkg/__init__.py" in inputs and not [key for key in inputs if "__pycache__" in key]
    assert inputs[f"{preparation.IN}/python_unbound.py"] == python.UNBOUND
    assert f"@sourcegraph/scip-python@{python.VERSION}" in asked["prepare"][2]
    assert result["runs"][0]["peak_mb"] == 400 and result["runs"][0]["seconds"] == 12.5
    built = _graphs(project, result["indexes"], ("python",), result["indexer"])
    expected = _graphs(project, [(FIXTURES / "python/index.scip", "")], ("python",), result["indexer"])
    assert built["python"]["edges"] == expected["python"]["edges"] and built["python"]["edges"]


@pytest.mark.parametrize("free, heap", [(2, 2048), (12.5, 8192)])
def test_the_heap_of_scip_python_follows_the_memory_of_its_container(sandbox, free, heap):
    """paperless-ngx on a Windows PC with 16 GB: with a fixed heap of 1,536 MB scip-python aborted (exit 134) at
    1.9 GB in a container of 10 GB, and Python had no graph."""
    from daodan.core import container, preparation
    project = _project(sandbox, "python")
    box = _container_python(sandbox, Box(FIXTURES / "python/index.scip"))
    sandbox["monkeypatch"].setattr(container, "free_memory", lambda: int(free * 2**30))
    python.index(project, sandbox["root"] / "work", environment=_environment(sandbox["root"]))
    asked = box.asked[0]
    assert preparation.node.heap_mb(asked["memory"]) == heap
    assert asked["env"]["NODE_OPTIONS"] == f"--max-old-space-size={heap}"
    assert "NODE_OPTIONS" not in asked["command"][2]  # the script does not replace it


def test_where_scip_python_cannot_start_and_no_container_engine_answers_it_is_unavailable(sandbox):
    from daodan.core import container
    project = _project(sandbox, "python")

    def no_engine():
        raise container.Gap("no container engine answers: neither docker nor podman", "start Docker or Podman")

    sandbox["monkeypatch"].setattr(container, "find_engine", no_engine)
    result = python.index(project, sandbox["root"] / "work")
    assert result["state"] == "unavailable" and f"scip-python {python.VERSION}" in result["reason"]
    assert "runs only in a container" in result["reason"] and "no container engine answers" in result["reason"]
    assert result["install"] == "start Docker or Podman"
    assert sandbox["web"].asked == [] and sandbox["fake"].calls == []  # nothing downloaded without an engine


def test_less_memory_than_the_indexer_needs_starts_nothing(sandbox):
    project = _project(sandbox, "python")
    sandbox["monkeypatch"].setattr(rx, "free_memory", lambda: python.MIN_FREE - 1)
    result = python.index(project, sandbox["root"] / "work")
    assert result["state"] == "unavailable" and "memory" in result["reason"]
    assert sandbox["fake"].calls == [] and sandbox["web"].asked == []


def test_under_one_gigabyte_of_disk_nothing_is_downloaded(sandbox):
    project = _project(sandbox, "python")
    usage = collections.namedtuple("usage", "total used free")
    sandbox["monkeypatch"].setattr(shutil, "disk_usage", lambda path: usage(500 * GB, 499.5 * GB, GB // 2))
    with pytest.raises(runtime.Unavailable) as raised:
        runtime.node(project)
    assert "0.5 GB free on the drive of" in raised.value.reason and "free at least 1 GB" in raised.value.install
    assert sandbox["web"].asked == [] and sandbox["fake"].calls == []


def test_node_and_npm_keep_their_caches_in_the_shared_directory(sandbox):
    project = _project(sandbox, "python")
    _tools(project, "python")
    shutil.rmtree(rx.shared_engine_dir("scip-python"))
    directory = runtime.node(project)
    runtime.npm_package(project, directory, "@sourcegraph/scip-python", python.VERSION)
    fake = sandbox["fake"]
    started = [(command, env) for (command, _cwd), env in zip(fake.calls, fake.envs)
               if Path(command[0]).stem in ("node", "npm")]
    assert {Path(command[0]).stem for command, _env in started} == {"node"}  # npm's own script runs on Daodan's Node
    assert len(started) == 1
    for command, env in started:
        assert env is not None, command
        assert Path(env["npm_config_cache"]).is_relative_to(sandbox["cache"])
        assert Path(env["NODE_COMPILE_CACHE"]).is_relative_to(sandbox["cache"])


def _rooted(index: Path, root: str) -> bytes:
    """`index` with `root` as its metadata's project root."""
    from daodan.core import scip_pb2
    parsed = scip_pb2.Index.FromString(index.read_bytes())
    parsed.metadata.project_root = root
    return parsed.SerializeToString()


@pytest.mark.parametrize("which", ["go", "rust"])
def test_two_mirrors_of_one_project_give_the_same_project_nodes(tmp_path, which):
    """A run's index names its mirror, a new temporary directory each time, as its root: the graph never reads it."""
    graphs = []
    for name, root in (("one", "file:///tmp/daodan-scip-go-1a2b"), ("two", "file://D:%5CTemp%5Cdaodan-scip-go-9z8y")):
        path = tmp_path / f"{name}.scip"
        path.write_bytes(_rooted(FIXTURES / which / "index.scip", root))
        graphs.append(_graphs(FIXTURES / which, [(path, "")], LANGUAGES[which], {"name": "x", "version": "1"}))
    assert (tmp_path / "one.scip").read_bytes() != (tmp_path / "two.scip").read_bytes()
    for language in LANGUAGES[which]:
        ids = [sorted(node["id"] for node in graph[language]["nodes"] if node["file"]) for graph in graphs]
        assert ids[0] and ids[0] == ids[1]
        assert graphs[0][language]["edges"] == graphs[1][language]["edges"]


def test_the_peak_is_none_when_no_run_measured_it():
    assert code_graph.indexer("tool", "1", [{"seconds": 1.0, "peak_mb": None}])["peak_mb"] is None
    assert code_graph.indexer("tool", "1", [{"seconds": 1.0, "peak_mb": None},
                                            {"seconds": 2.0, "peak_mb": 300}])["peak_mb"] == 300
    assert code_graph.indexer("tool", "1", [])["peak_mb"] is None


def test_every_indexer_declares_the_memory_it_needs():
    assert [module.MIN_FREE // 2**20 for module in (go, typescript, python)] == [4096, 3072, 1920]
