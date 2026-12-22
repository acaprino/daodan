"""What the host starts runs nothing of the analyzed project (AGENTS.md): no program found in the project's folder,
no module imported from it.

    python -B -m pytest -q -p no:cacheprovider tests/test_codebase_map_host_programs.py
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import stat
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]

from daodan.core import code_graph  # noqa: E402
from daodan.core import container  # noqa: E402
from daodan.core import engine_pass  # noqa: E402
from daodan.core import engine_tools  # noqa: E402
from daodan.core import tree_scope  # noqa: E402
from daodan.core import usage_finder  # noqa: E402


def _planted(folder: Path, name: str) -> Path:
    """A program named `name` in `folder`, as Windows would start it (`.bat` there)."""
    path = folder / (f"{name}.bat" if os.name == "nt" else name)
    path.write_text("echo planted\n", encoding="utf-8")
    path.chmod(path.stat().st_mode | stat.S_IEXEC)
    return path


def test_a_program_is_found_on_absolute_path_entries_only(tmp_path, monkeypatch):
    """Windows, and `shutil.which` there, look in the working directory first, and an analysis runs with the
    analyzed project as its working directory: its own `docker.bat`, `podman.bat`, `npm.bat` or `wsl.exe` would run.
    `tree_scope.program` reads only absolute PATH entries, as `git_executable` does."""
    project, tools = tmp_path / "project", tmp_path / "tools"
    project.mkdir()
    tools.mkdir()
    for name in ("docker", "podman", "npm", "wsl"):
        _planted(project, name)
    monkeypatch.chdir(project)
    monkeypatch.setenv("PATH", os.pathsep.join([".", "project", ""]))
    assert [tree_scope.program(name) for name in ("docker", "podman", "npm", "wsl")] == [None] * 4
    assert container.wsl_executable() in (None, str(Path(os.environ.get("SystemRoot", r"C:\Windows"))
                                                    / "System32" / "wsl.exe"))
    monkeypatch.delenv("DAODAN_CONTAINER", raising=False)
    monkeypatch.setenv("SystemRoot", str(tmp_path))  # no wsl.exe of the system either: a gap on every system
    with pytest.raises(container.Gap):
        container.find_engine()  # never the project's docker, podman or wsl, nor the user's engine
    tool = _planted(tools, "npm")
    monkeypatch.setenv("PATH", os.pathsep.join([".", str(tools)]))
    assert tree_scope.program("npm") == str(tool)


def test_the_comment_rewriter_runs_no_formatter_on_the_host(tmp_path, monkeypatch):
    """prettier loads `prettier.config.js` and its plugins, ruff and black read the project's pyproject: a formatter
    over the project's file runs the project's configuration. The rewrite leaves formatting undone and says why
    (D-256); no program starts, though one of each name is on PATH."""
    import subprocess
    from daodan.core import comment_rewriter
    marker, project, tools = tmp_path / "ran", tmp_path / "project", tmp_path / "tools"
    project.mkdir()
    tools.mkdir()
    (project / "prettier.config.js").write_text(f"require('fs').writeFileSync({str(marker)!r}, 'config');\n"
                                                "module.exports = {};\n", encoding="utf-8")
    (project / "app.js").write_text("// increment i\ni++;\n", encoding="utf-8")
    for name in ("prettier", "biome", "ruff", "black", "rustfmt", "gofmt"):
        path = tools / (f"{name}.bat" if os.name == "nt" else name)
        path.write_text(f"echo {name} > {marker}\n", encoding="utf-8")
        path.chmod(path.stat().st_mode | stat.S_IEXEC)
    monkeypatch.setenv("PATH", os.pathsep.join([str(tools), os.environ.get("PATH", "")]))
    started = []
    monkeypatch.setattr(subprocess, "run", lambda *args, **kwargs: started.append(args) or pytest.fail("a process"))
    _rewritten, changes = comment_rewriter.rewrite_file(project / "app.js", dry_run=False)
    assert not marker.exists() and started == []
    assert changes[-1] == comment_rewriter.FORMAT_UNDONE


@pytest.mark.skipif(sys.platform == "win32", reason="the memory probe wraps a run on POSIX only")
def test_the_memory_probe_imports_nothing_from_the_folder_it_runs_in(tmp_path):
    """`code_graph.measured` wraps an indexer in this Python with `-c`, started in the project's folder or its mirror:
    with `-c` Python puts that folder first on `sys.path`, so a project's `subprocess.py` or `resource.py` would
    run on the host. The probe runs isolated (`-I`)."""
    marker, folder = tmp_path / "ran", tmp_path / "project"
    folder.mkdir()
    for name in ("subprocess", "resource", "sys"):
        (folder / f"{name}.py").write_text(f"open({str(marker)!r}, 'a').write({name!r})\nraise SystemExit(3)\n",
                                           encoding="utf-8")
    run = code_graph.measured([sys.executable, "-I", "-c", "pass"], str(folder), None, 60)
    assert not marker.exists() and run["returncode"] == 0 and run["peak_mb"] is not None


def test_python_children_start_outside_the_analysed_folder(tmp_path, monkeypatch):
    from types import SimpleNamespace
    from daodan.core import embedding_worker, mcp_service

    project, marker = tmp_path / "checkout", tmp_path / "imported"
    project.mkdir()
    for module in ("argparse", "json", "pathlib"):
        (project / f"{module}.py").write_text(f"open({str(marker)!r}, 'a').close()\nraise SystemExit(3)\n")
    monkeypatch.chdir(project)
    monkeypatch.setenv("PYTHONPATH", str(ROOT))
    # MCP invokes the real snapshot CLI. The inventory includes all three inert files.
    assert mcp_service.MapService(project)._command("scope", project)["files"] == 3
    with pytest.raises(ValueError, match="local model"):
        embedding_worker.ProcessProvider(sys.executable, tmp_path / "missing", tmp_path)

    # Use a minimal stage report to exercise both launch paths without running an indexer.
    def command(path):
        return [sys.executable, "-B", "-c",
                "import json, pathlib, sys\n"
                "pathlib.Path(sys.argv[1]).write_text(json.dumps({'available': True, 'cwd': str(pathlib.Path.cwd())}))",
                str(path)]

    report = tmp_path / "detached.json"
    with (tmp_path / "child.log").open("wb") as log:
        child = engine_pass._spawn_detached(command(report), log)
        assert child.wait(timeout=30) == 0
    assert Path(json.loads(report.read_bytes())["cwd"]) == ROOT
    monkeypatch.setattr(engine_pass, "stage_command", lambda spec, manifest, report: command(report))
    spec = SimpleNamespace(name="probe", needs_container=False)
    state, _, _, stage = engine_pass._launch(spec, ["python"], tmp_path / "manifest.sqlite")
    assert state is None and Path(stage["cwd"]) == ROOT
    assert not marker.exists()


# ------------------------------------------------------------------ a program named without its folder

def _program(folder: Path, name: str, source: str) -> Path:
    """A program named `name` in `folder` that runs `source` in this Python, isolated: on Windows a real `.exe`, by
    the launcher pip writes for a console script, so that a name without a folder finds it as it finds any other."""
    if os.name == "nt":
        from pip._vendor.distlib.scripts import ScriptMaker
        script = folder.parent / f"{folder.name}-scripts" / name.removesuffix(".exe")
        script.parent.mkdir(exist_ok=True)
        script.write_text(f"#!python -I\n{source}", encoding="utf-8")
        maker = ScriptMaker(str(script.parent), str(folder))
        maker.executable = sys.executable
        return Path(maker.make(script.name)[0])
    path = folder / name
    path.write_text(f"#!{sys.executable} -I\n{source}", encoding="utf-8")
    path.chmod(0o755)
    return path


def _marked(folder: Path, name: str, mark: Path, code: int = 0) -> Path:
    """A program named `name` in `folder` that says in `mark` that it started and with what, then ends with `code`."""
    return _program(folder, name, f"""import sys
with open({str(mark)!r}, "a", encoding="utf-8") as said:
    said.write(" ".join(sys.argv) + "\\n")
sys.exit({code})
""")


@pytest.fixture
def searched(tmp_path, monkeypatch):
    """A project that is the working directory and is searched for a program's name before the PATH's own folder:
    what Windows does with every name written without a folder, and any system whose PATH holds a relative entry.
    `(project, tools, what the project's programs said, what the PATH's said)`."""
    project, tools = tmp_path / "project", tmp_path / "tools"
    project.mkdir()
    tools.mkdir()
    monkeypatch.chdir(project)
    monkeypatch.setenv("PATH", os.pathsep.join([".", str(tools)]))
    return project, tools, tmp_path / "the-project-s-ran", tmp_path / "the-path-s-ran"


def test_clone_saved_runs_and_review_use_only_the_trusted_git(searched, tmp_path):
    from daodan.core import repository, review_experience, run_store

    project, tools, ran, own = searched
    _marked(project, "git", ran)
    _marked(tools, "git", own, code=1)
    with pytest.raises(ValueError, match="checkout failed"):
        repository._clone("https://github.com/example/sample", "main", tmp_path / "copy", tmp_path / "git-work")
    assert run_store.tracked(project) is None
    assert review_experience.checkout_home(project) == project
    clone, saved, review = own.read_text().splitlines()
    assert "clone " in clone and "--template=" in clone and "--no-recurse-submodules" in clone
    assert "--git-path index" in saved
    assert "--git-common-dir" in review
    for line in (clone, saved, review):
        assert "core.fsmonitor=false" in line and "core.hooksPath=/dev/null" in line
    assert not ran.exists()


def test_compose_env_sees_only_generated_services_and_staged_files(searched, monkeypatch):
    from daodan.core import compose_env

    project, tools, ran, own = searched
    _marked(project, "docker-compose", ran)
    (project / "compose.yaml").write_text("services: {local: {image: unused}}")
    monkeypatch.setenv("COMPOSE_FILE", str(project / "compose.yaml"))
    binary = _program(tools, "docker-compose", f"""import json, os, sys
from pathlib import Path
config = json.load(sys.stdin)
assert not os.getenv('COMPOSE_FILE') and Path.cwd() != Path({str(project)!r})
assert config == {{'services': {{'reader-0': {{'image': 'scratch', 'env_file': ['vars-0.env']}}}}}}
assert Path('vars-0.env').read_bytes() == b'PORT=5000'
assert not Path('empty').read_bytes()
Path({str(own)!r}).touch()
print(json.dumps({{'services': {{'reader-0': {{'environment': {{'PORT': '5000'}}}}}}}}))
""")
    assert compose_env.read(binary, {"example.env": b"PORT=5000"}) == {"example.env": {"PORT": "5000"}}
    assert own.exists() and not ran.exists()


def test_uv_setup_runs_outside_the_checkout_with_configuration_disabled(searched, tmp_path, monkeypatch):
    import subprocess
    from daodan.core import engine_tools

    project, tools, ran, own = searched
    (project / "uv.toml").write_text("offline = true")
    _marked(project, "uv", ran)
    uv = _program(tools, "uv", f"""import sys
from pathlib import Path
Path({str(own)!r}).write_text(" ".join([str(Path.cwd()), *sys.argv[1:]]))
sys.exit(1)
""")
    monkeypatch.setattr(engine_tools, "uv_binary", lambda: uv)
    monkeypatch.setattr(engine_tools, "shared_cache_dir", lambda: tmp_path / "cache")
    monkeypatch.setattr(engine_tools, "ENVIRONMENT_MIN_FREE", 0)
    with pytest.raises(subprocess.SubprocessError, match="uv could not provide"):
        engine_tools.python_environment(project, [], python="3.13")
    command = own.read_text()
    assert command.startswith(f"{tmp_path / 'cache' / 'python'} venv ") and "--no-config" in command
    assert not ran.exists()


def test_library_table_uses_the_docker_of_an_absolute_path_only(searched, monkeypatch):
    import subprocess
    from daodan.core.preparation import libraries

    project, tools, ran, own = searched
    _marked(project, "docker", ran)
    trusted = _marked(tools, "docker", own, code=1)
    run = subprocess.run

    def checked(argv, **kwargs):
        assert Path(argv[0]) == trusted
        return run(argv, **kwargs)

    monkeypatch.setattr(subprocess, "run", checked)
    with pytest.raises(subprocess.CalledProcessError):
        libraries.build("fixture")
    assert "run --rm fixture" in own.read_text() and not ran.exists()
    trusted.unlink()
    with pytest.raises(FileNotFoundError, match="docker"):
        libraries.build("fixture")


def test_a_pass_is_ended_by_the_taskkill_of_the_path_never_by_the_project_s(searched, monkeypatch):
    project, tools, ran, own = searched
    for name in ("taskkill", "taskkill.exe"):
        _marked(project, name, ran)
    _marked(tools, "taskkill.exe", own)
    with monkeypatch.context() as windows:
        windows.setattr(os, "name", "nt")  # the branch of Windows, on the programs above
        engine_pass._terminate_tree(4242)
        (tools / "taskkill.exe").unlink()
        with pytest.raises(OSError, match="taskkill"):  # no name without a folder is tried instead
            engine_pass._terminate_tree(4242)
    assert not ran.exists(), ran.read_text(encoding="utf-8")
    assert own.read_text(encoding="utf-8").split() == [str(tools / "taskkill.exe"), "/PID", "4242", "/T", "/F"]


def test_the_memory_of_wsl_is_read_by_the_tasklist_of_the_path_never_by_the_project_s(searched, monkeypatch):
    project, tools, ran, own = searched
    for name in ("tasklist", "tasklist.exe"):
        _marked(project, name, ran)
    _marked(tools, "tasklist.exe", own)
    with monkeypatch.context() as windows:
        windows.setattr(os, "name", "nt")  # the branch of Windows, on the programs above
        assert engine_tools._wsl_machine() == 0  # it printed no row
        (tools / "tasklist.exe").unlink()
        assert engine_tools._wsl_machine() == 0  # no name without a folder is tried instead
    assert not ran.exists(), ran.read_text(encoding="utf-8")
    assert own.read_text(encoding="utf-8").split()[0] == str(tools / "tasklist.exe")


def test_without_wsl_nothing_named_wsl_is_started(searched, monkeypatch):
    project, tools, ran, _own = searched
    monkeypatch.setenv("SystemRoot", str(tools))  # nor the wsl.exe of the system
    _marked(project, "wsl.exe", ran)
    assert container.wsl_executable() is None
    for start in (lambda: container.wsl("--status"), container.distro_argv):
        with pytest.raises(container.Gap) as gap:
            start()
        assert gap.value.cause == "WSL is not installed"
    assert not ran.exists(), ran.read_text(encoding="utf-8")


@pytest.mark.skipif(os.name == "nt", reason="unshare and nsenter are Linux programs")
def test_without_unshare_or_nsenter_on_absolute_path_nothing_of_the_project_is_started(searched):
    """Host namespace tools (`unshare`, `nsenter`) for Linux Kiri are resolved only from absolute PATH entries,
    never from the analyzed project's working directory (AGENTS.md inviolable rule)."""
    from daodan.core import kiri_linux
    project, _tools, ran, _own = searched
    for name in ("unshare", "nsenter"):
        _marked(project, name, ran)
    assert kiri_linux.host_tool("unshare") is None
    assert kiri_linux.host_tool("nsenter") is None
    with pytest.raises(container.Gap, match="util-linux"):
        kiri_linux.check_tools()
    assert not ran.exists(), ran.read_text(encoding="utf-8")


def test_usages_are_searched_by_a_tool_of_the_path_or_by_python_never_by_the_project_s(searched):
    """A project's own `rg` or `grep` would also choose the answer: here each says there is no match."""
    project, tools, ran, own = searched
    (project / "a.py").write_text("class Engine:\n    pass\n\n\nEngine()\n", encoding="utf-8")
    for name in ("rg", "grep"):
        _marked(project, name, ran, code=1)
    found = usage_finder.find_usages_with_grep("Engine", [project])
    assert {usage.line_number for usage in found} == {1, 5}  # no tool on the PATH: Python's own search
    trusted = _marked(tools, "rg", own, code=1)
    assert usage_finder.find_usages_with_grep("Engine", [project]) == []  # the PATH's tool answers
    assert own.read_text(encoding="utf-8").startswith(f"{trusted} -n --with-filename -F -e Engine -- ")
    assert not ran.exists(), ran.read_text(encoding="utf-8")


def test_model_engines_resolve_only_from_absolute_path_and_boxes_pass_empty_temp_cwd(tmp_path, monkeypatch):
    """`claude`, `codex`, `command` and stdio `mcp` engines resolve bare names from absolute PATH entries only
    (`tree_scope.program`), never from the project's working directory or relative PATH entries, and `delegated_tasks.run`
    passes an empty temporary `cwd` outside the project."""
    from daodan.core import delegated_tasks, engines, secret_mask
    project, tools = tmp_path / "project", tmp_path / "tools"
    project.mkdir()
    tools.mkdir()
    for name in ("claude", "codex", "ollama", "mcp-srv"):
        _planted(project, name)
    monkeypatch.chdir(project)
    monkeypatch.setenv("PATH", os.pathsep.join([".", "project", ""]))
    assert [engines._program(name) for name in ("claude", "codex", "ollama", "mcp-srv")] == [None] * 4
    bad_names = ["", ".", "..", "./claude", "../claude", "project/claude"]
    if os.name == "nt":
        bad_names += [r".\claude", "C:claude.exe"]
    assert [engines._program(name) for name in bad_names] == [None] * len(bad_names)
    assert engines._program(sys.executable) == sys.executable
    for engine in (
        engines.configured({"engine": "claude_code"}, environment={"PATH": "."}),
        engines.configured({"engine": "codex"}, environment={"PATH": "."}),
        engines.configured({"engine": "remote", "base_url": "http://127.0.0.1:11434/v1", "model": "qwen3"}, environment={"PATH": "."}),
    ):
        outcome = engine.run({"prompt": "p"})
        assert outcome["state"] == "failed" and "mukade is not installed" in (outcome["cause"] or ""), outcome
    tool = _planted(tools, "claude")
    monkeypatch.setenv("PATH", os.pathsep.join([".", str(tools)]))
    assert engines._program("claude") == str(tool)

    monkeypatch.setattr(secret_mask, "masked", lambda text, _name: {"text": text, "found": 0, "kinds": []})
    seen: list[tuple[Path, list[str]]] = []

    class CapturingEngine:
        NAME = "capture"

        def run(self, task, say=lambda kind, **data: None, cancelled=lambda: False):
            cwd = Path(task["cwd"]).resolve()
            seen.append((cwd, os.listdir(cwd)))
            return {"state": "done", "text": json.dumps({"ok": True}), "session": None, "cause": None}

    schema = {"type": "object", "properties": {"ok": {"type": "boolean"}}, "required": ["ok"]}
    box = delegated_tasks.Task(
        name="probe",
        version=1,
        schema=schema,
        asked=lambda _given, ask, _project: ask("sys", schema, "hello"),
        check=lambda _given, output, _project: (output, []),
    )
    record = delegated_tasks.run(box, {}, CapturingEngine(), project)
    assert record["state"] == "ran" and len(seen) == 1
    box_cwd, listed = seen[0]
    assert listed == [] and box_cwd != project.resolve() and not box_cwd.is_relative_to(project.resolve())
    assert not box_cwd.exists()


def test_model_engines_run_nothing_planted_in_the_project_and_start_outside_it(searched):
    """Project-planted `claude`, `codex`, `ollama`, `vago`, or `mukade` binaries never run on the host."""
    from daodan.core import engines
    project, _tools, ran, _own = searched
    for name in ("claude", "codex", "ollama", "vago", "mukade"):
        _marked(project, name, ran)
    for engine in (
        engines.configured({"engine": "claude_code"}, environment={"PATH": "."}),
        engines.configured({"engine": "codex"}, environment={"PATH": "."}),
        engines.configured({"engine": "remote", "base_url": "http://127.0.0.1:11434/v1", "model": "qwen3"}, environment={"PATH": "."}),
    ):
        outcome = engine.run({"prompt": "p"})
        assert outcome["state"] == "failed" and "mukade is not installed" in (outcome["cause"] or ""), outcome
    assert not ran.exists(), ran.read_text(encoding="utf-8")


def test_vago_and_mukade_resolve_safely_and_never_start_project_planted_binaries(tmp_path, monkeypatch):
    """`vago` and `mukade` resolve from explicit absolute env overrides, `DAODAN_TOOLS_DIR`, or absolute PATH
    entries only — never from the project's working directory or relative overrides/PATH entries."""
    from daodan.core import engines
    project, tools = tmp_path / "project", tmp_path / "tools"
    project.mkdir()
    tools.mkdir()
    for name in ("vago", "mukade"):
        _planted(project, name)
    monkeypatch.chdir(project)
    monkeypatch.setenv("PATH", os.pathsep.join([".", "project", ""]))
    monkeypatch.delenv("DAODAN_VAGO", raising=False)
    monkeypatch.delenv("DAODAN_MUKADE", raising=False)
    monkeypatch.delenv("DAODAN_TOOLS_DIR", raising=False)
    assert engines.vago_executable() is None
    assert engines.mukade_executable() is None
    assert engines.vago_executable({"DAODAN_VAGO": "./vago", "PATH": "."}) is None
    assert engines.mukade_executable({"DAODAN_MUKADE": "./mukade", "PATH": "."}) is None
    assert engines.discover_harnesses()["available"] is False
    assert engines.list_models("claude_code")["ok"] is False
    assert engines.MukadeHarness("claude_code", seconds=10).run({"prompt": "p"})["state"] == "failed"
    assert engines.MukadeRemote("https://api.example/v1", "m", seconds=10).run({"prompt": "p"})["state"] == "failed"
    bundled_vago = _planted(tools, "vago")
    bundled_mukade = _planted(tools, "mukade")
    assert engines.vago_executable({"PATH": os.pathsep.join([".", str(tools)])}) == str(bundled_vago)
    monkeypatch.setenv("PATH", str(tools))
    assert engines.mukade_executable({}) is None
    env = {"DAODAN_TOOLS_DIR": str(tools), "PATH": "."}
    assert engines.vago_executable(env) == str(bundled_vago)
    assert engines.mukade_executable(env) == str(bundled_mukade)
    assert engines.vago_executable({"DAODAN_TOOLS_DIR": "tools", "PATH": "."}) is None
    assert engines.vago_executable({"DAODAN_VAGO": str(bundled_vago), "PATH": "."}) == str(bundled_vago)
    assert engines.mukade_executable({"DAODAN_MUKADE": str(bundled_mukade), "PATH": "."}) == str(bundled_mukade)
    # Canonical Mukade engines only: zero legacy adapters or aliases
    assert isinstance(engines.configured({"engine": "claude_code", "model": "gpt-4o"}, environment={"PATH": ""}), engines.MukadeHarness)
    assert isinstance(engines.configured({"engine": "codex", "model": "gpt-4o"}, environment={"PATH": ""}), engines.MukadeHarness)
    ollama = engines.configured({"engine": "remote", "base_url": "http://127.0.0.1:11434/v1", "model": "qwen3"}, environment={"PATH": ""})
    assert isinstance(ollama, engines.MukadeRemote) and ollama.NAME == "remote" and ollama.protocol == "openai-chat"
    for removed in ("OpenAICompatible", "ClaudeCode", "Codex", "Command", "McpTool"):
        assert not hasattr(engines, removed), removed
    for bad in (
        lambda: engines.MukadeHarness(123),
        lambda: engines.MukadeHarness("claude_code", model="a\x00b"),
        lambda: engines.MukadeHarness("claude_code", root="rel/root"),
        lambda: engines.MukadeRemote(123, "m"),
        lambda: engines.MukadeRemote("https://api.example/v1", "m\x00"),
    ):
        with pytest.raises(ValueError):
            bad()
    # Isolated desktop bundle fallback (<runtime>/../tools) when DAODAN_TOOLS_DIR is unset
    fake_bundle = tmp_path / "bundle"
    (fake_bundle / "runtime").mkdir(parents=True)
    (fake_bundle / "tools").mkdir()
    iso_vago = _planted(fake_bundle / "tools", "vago")
    fake_py = fake_bundle / "runtime" / "python.exe"
    fake_py.write_text("", encoding="utf-8")
    monkeypatch.setattr(engines.sys, "flags", type("Flags", (), {"isolated": 1})())
    monkeypatch.setattr(engines.sys, "executable", str(fake_py))
    assert engines.vago_executable({"PATH": ""}) == str(iso_vago)


@pytest.mark.skipif(os.name == "nt", reason="the stand-in CLIs are scripts that answer with POSIX paths")
def test_vago_and_mukade_end_to_end_with_fake_clis_never_run_project_code(searched, tmp_path):
    """Vago discovery, Mukade model listing, Mukade harness/remote asks, MCP isolation, and App routes all use
    the resolved suite CLIs outside the project and never execute project-planted `vago`/`mukade`."""
    from daodan.core import app as launcher, engines
    project, tools, ran, own = searched
    for name in ("vago", "mukade"):
        _marked(project, name, ran)

    vago_bin = tools / "vago"
    vago_bin.write_text(
        f"#!{sys.executable}\n"
        "import json, os, sys\n"
        f"with open({str(own)!r}, 'a', encoding='utf-8') as f:\n"
        "    f.write(json.dumps({'bin': 'vago', 'argv': sys.argv[1:], 'cwd': os.getcwd()}) + '\\n')\n"
        "print(json.dumps({'schema': 'vago.installations/1', 'installations': [\n"
        "    {'target': 'claude_code@native', 'harness': 'claude_code', 'display': 'Claude Code', 'name': 'claude_code@native',\n"
        "     'kind': 'system', 'bundled': False, 'status': 'ok', 'active': True, 'version': '2.1.340',\n"
        "     'executable': {'path': '/opt/claude'}, 'home': {'path': '/home/u/.claude'}},\n"
        "    {'target': 'claude_code@vscode', 'harness': 'claude_code', 'display': 'Claude Code', 'name': 'claude_code@vscode',\n"
        "     'kind': 'system', 'bundled': True, 'status': 'ok', 'active': False, 'version': '2.1.330',\n"
        "     'executable': {'path': '/opt/vscode/claude'}, 'home': {'path': '/home/u/.claude'}},\n"
        "    {'target': 'opencode@portable', 'harness': 'opencode', 'display': 'OpenCode', 'name': 'opencode@portable',\n"
        "     'kind': 'portable', 'bundled': False, 'status': 'ok', 'active': False, 'version': '1.0',\n"
        "     'folder': '/portables/oc-box', 'executable': {'path': '/portables/oc-box/opencode'}, 'home': {'path': '/portables/oc-box/home'}},\n"
        "]}))\n",
        encoding="utf-8",
    )
    vago_bin.chmod(0o755)

    mukade_bin = tools / "mukade"
    mukade_bin.write_text(
        f"#!{sys.executable}\n"
        "import json, os, sys, time\n"
        "from pathlib import Path\n"
        "args = sys.argv[1:]\n"
        "if 'EARLY_EXIT' in args:\n"
        "    print(json.dumps({'schema': 'mukade.ask/1', 'ok': False, 'error': {'message': 'early refusal'}}))\n"
        "    sys.exit(2)\n"
        "if 'SLOW_CALL' in args:\n"
        "    time.sleep(10)\n"
        "stdin_data = sys.stdin.read() if args and args[0] == 'ask' else ''\n"
        "mcp_cfg = json.loads(Path(args[args.index('--mcp') + 1]).read_text(encoding='utf-8')) if '--mcp' in args else None\n"
        "schema_cfg = json.loads(Path(args[args.index('--schema') + 1]).read_text(encoding='utf-8')) if '--schema' in args else None\n"
        "system_cfg = Path(args[args.index('--system-file') + 1]).read_text(encoding='utf-8') if '--system-file' in args else None\n"
        f"with open({str(own)!r}, 'a', encoding='utf-8') as f:\n"
        "    f.write(json.dumps({'bin': 'mukade', 'argv': args, 'cwd': os.getcwd(), 'stdin': stdin_data,\n"
        "                        'key': os.environ.get('DAODAN_MUKADE_API_KEY'),\n"
        "                        'data_dir': os.environ.get('MUKADE_DATA_DIR'),\n"
        "                        'intent_dir': os.environ.get('MUKADE_INTENT_DIR'),\n"
        "                        'mcp_cfg': mcp_cfg, 'schema_cfg': schema_cfg, 'system_cfg': system_cfg}) + '\\n')\n"
        "if args and args[0] == 'harnesses':\n"
        "    name = args[1]\n"
        "    said = ({'supported': False, 'reason': 'no switch removes its tools'} if name == 'antigravity' else\n"
        "            {'supported': True, 'partial': name == 'codex', 'how': 'switches', 'remaining': 'apply_patch'})\n"
        "    print(json.dumps({'schema': 'mukade.harnesses/1', 'harnesses': [{'harness': name, 'no_tools': said,\n"
        "        'system': {'mode': 'native', 'how': 'its switch'}}]}))\n"
        "elif args and args[0] == 'models':\n"
        "    target = args[1]\n"
        "    print(json.dumps({'schema': 'mukade.models/1', 'harnesses': [{'harness': target, 'ok': True,\n"
        "        'source': 'endpoint' if target == 'remote' else 'catalog', 'note': 'ok',\n"
        "        'models': [{'spec': 'sonnet', 'id': 'sonnet', 'provider': None, 'name': 'Sonnet', 'efforts': ['low', 'high'],\n"
        "                    'default_effort': 'high', 'hidden': False}]}]}))\n"
        "elif args and args[0] == 'ask':\n"
        "    reply = stdin_data.strip().split()[-1] if 'word and nothing else:' in stdin_data else 'answered'\n"
        "    tcalls = [{'name': 'codebase_map_read', 'server': 'daodan', 'is_error': False, 'duration_ms': 12}] if '--mcp' in args else []\n"
        "    print(json.dumps({'schema': 'mukade.ask/1', 'ok': True, 'harness': args[1], 'text': reply, 'session_id': None, 'tool_calls': tcalls}))\n",
        encoding="utf-8",
    )
    mukade_bin.chmod(0o755)

    env = {"DAODAN_TOOLS_DIR": str(tools), "PATH": os.pathsep.join([".", str(tools)])}
    found = engines.discover_harnesses(env)
    assert found["available"] is True and len(found["installations"]) == 3
    assert [row["selectable"] for row in found["installations"]] == [True, False, True]
    assert found["installations"][2]["home"] == "/portables/oc-box"  # portable folder (marker dir), not /home

    listed_local = engines.list_models("claude_code", exe="/opt/claude", root="/home/u/.claude", environment=env)
    assert listed_local["ok"] is True and listed_local["models"][0]["spec"] == "sonnet"
    assert engines.list_models("claude", environment=env)["ok"] is False
    assert engines.list_models("openai", base_url="https://api.example/v1", environment=env)["ok"] is False

    listed_openai = engines.list_models("remote", base_url="https://api.example/v1", protocol="openai-chat", environment=env)
    assert listed_openai["ok"] is True

    listed_remote = engines.list_models(
        "remote", base_url="https://api.example/v1", protocol="anthropic", api_key="sk-secret-value", environment=env,
    )
    assert listed_remote["ok"] is True and listed_remote["source"] == "endpoint"

    # A configured Codex uses Mukade's read-only --no-tools even when its model retains tools.
    h_out = engines.MukadeHarness("claude_code", model="sonnet", effort="high", environment=env).run({"prompt": "hi"})
    assert h_out["state"] == "done" and h_out["text"] == "answered"
    for other_harness in ("hermes", "deepseek_harness", "codex"):
        assert engines.MukadeHarness(other_harness, environment=env).run({"prompt": "hi"})["state"] == "done"
        refused = engines.MukadeHarness(other_harness, model="EARLY_EXIT", environment=env).run({"prompt": "hi"})
        assert refused["state"] == "failed" and refused["cause"] == "early refusal"
    refused = engines.MukadeHarness("antigravity", environment=env).run({"prompt": "hi"})
    assert refused["state"] == "failed" and "no switch removes its tools" in refused["cause"]

    # Early exit without reading large stdin preserves Mukade's real JSON error; cancel and timeout stop cleanly
    early = engines.MukadeHarness("claude_code", model="EARLY_EXIT", environment=env).run({"prompt": "x" * 200_000})
    assert early["state"] == "failed" and early["cause"] == "early refusal"
    assert engines.MukadeHarness("claude_code", model="SLOW_CALL", environment=env).run(
        {"prompt": "hi"}, cancelled=lambda: True,
    )["state"] == "cancelled"
    timed = engines.MukadeHarness("claude_code", model="SLOW_CALL", seconds=1, environment=env)
    st, _c, _p, _e = engines._run_tool_json([str(mukade_bin), "ask", "claude_code", "--model", "SLOW_CALL"], stdin_text="hi", env=env, timeout=1)
    assert st == "timeout" and timed.mukade_harness == "claude_code"

    # Only the two harnesses with a Daodan MCP adapter can use the map.
    mcp = {"command": "/usr/bin/python3", "args": ["-I", "-m", "daodan", "mcp"]}
    tools_spec = [{"name": "codebase_map_read"}]
    c_out = engines.MukadeHarness("claude_code", environment=env).run({"prompt": "hi", "mcp": mcp, "tools": tools_spec})
    x_out = engines.MukadeHarness("codex", environment=env).run({"prompt": "hi", "mcp": mcp, "tools": tools_spec})
    p_out = engines.MukadeHarness("pi", environment=env).run({"prompt": "hi", "mcp": mcp, "tools": tools_spec})
    assert c_out["state"] == x_out["state"] == "done"
    s_out = engines.MukadeHarness("claude_code", environment=env).run(
        {"prompt": "hi", "system": "-rules", "mcp": mcp, "tools": tools_spec})
    assert s_out["state"] == "done"
    assert p_out["state"] == "failed" and "isolated Daodan MCP" in (p_out["cause"] or "")

    # Remote ask via Mukade v0.1.1: key passes only via env var; --mcp + --schema work across all 3 protocols;
    # in-process Python tool callbacks without --mcp still fail closed on non-openai-chat.
    remote_eng = engines.MukadeRemote(
        "https://api.example/v1", "claude-sonnet", protocol="anthropic", api_key="sk-secret-value",
        effort="high", environment=env,
    )
    assert remote_eng.DECODES is True
    r_out = remote_eng.run({"system": "--starts-with-dash", "prompt": "hi"})
    assert r_out["state"] == "done" and r_out["text"] == "answered"
    assert remote_eng.run({"prompt": "hi", "tools": tools_spec})["state"] == "failed"
    events: list[tuple[str, dict]] = []
    schema_obj = {"type": "object", "properties": {"ok": {"type": "boolean"}}, "required": ["ok"]}
    r_mcp = remote_eng.run(
        {"prompt": "hi", "mcp": mcp, "tools": tools_spec, "schema": schema_obj},
        say=lambda kind, **data: events.append((kind, data)),
    )
    assert r_mcp["state"] == "done" and any(k == "tool" and d["name"] == "codebase_map_read" for k, d in events)
    # Fail-closed MCP perimeter: console-script daodan mcp gets --allow-tools, empty tools on Daodan MCP falls back to --no-tools,
    # non-Daodan / HTTP MCP refuses an unenforced tools allowlist, empty schema {} is omitted, and MukadeHarness rejects URL MCP.
    script_mcp = {"command": "/usr/local/bin/daodan", "args": ["mcp", "--project", "/tmp/p"]}
    assert remote_eng.run({"prompt": "hi", "mcp": script_mcp, "tools": tools_spec, "schema": {}})["state"] == "done"
    assert remote_eng.run({"prompt": "hi", "mcp": mcp})["state"] == "done"
    assert remote_eng.run({"prompt": "hi", "mcp": "http://127.0.0.1:8765/mcp", "tools": tools_spec})["state"] == "failed"
    assert remote_eng.run({"prompt": "hi", "mcp": "/etc/passwd"})["state"] == "failed"
    assert remote_eng.run({"prompt": "hi", "mcp": "--bad-flag"})["state"] == "failed"
    assert remote_eng.run({"prompt": "hi", "schema": schema_obj, "schema_name": "-bad"})["state"] == "failed"
    assert remote_eng.run({"prompt": "hi", "mcp": {"command": "/usr/bin/other"}, "tools": tools_spec})["state"] == "failed"
    assert engines.MukadeHarness("claude_code", environment=env).run({"prompt": "hi", "mcp": "http://127.0.0.1:8765/mcp"})["state"] == "failed"
    assert engines.MukadeHarness("claude_code", environment=env).run({"prompt": "hi", "tools": tools_spec})["state"] == "failed"
    # _ask_outcome requires exit code 0, string text, and feeds tool errors into capture_refusals.
    from daodan.core import llm_orchestrator
    assert engines._ask_outcome("done", 1, {"schema": "mukade.ask/1", "ok": True, "text": "x"}, "", 10, lambda *a, **k: None)["state"] == "failed"
    assert engines._ask_outcome("done", 0, {"schema": "mukade.ask/1", "ok": True, "text": 42}, "", 10, lambda *a, **k: None)["state"] == "failed"
    refused: list[str] = []
    out_err_tool = engines._ask_outcome(
        "done", 0,
        {"schema": "mukade.ask/1", "ok": True, "text": "done",
         "tool_calls": [{"name": "codebase_map_flows", "is_error": True, "error": "invalid rule"}]},
        "", 10, llm_orchestrator.capture_refusals(refused),
    )
    assert out_err_tool["state"] == "done" and refused == ["invalid rule"]
    # Probe: remote uses mukade directly (tools=None via MCP); opencode reports tools=False; missing mukade fails
    probed_remote = engines.probe(remote_eng, tmp_path)
    assert probed_remote["reachable"] is True and probed_remote["tools"] is None
    assert engines.probe(engines.MukadeHarness("opencode", environment=env), tmp_path)["tools"] is False
    assert engines.probe(engines.MukadeRemote("https://api.example/v1", "m", environment={"PATH": ""}), tmp_path)["reachable"] is False

    # delegated_tasks.engine_of routes canonical remote and harness settings cleanly
    from daodan.core import delegated_tasks
    assert isinstance(delegated_tasks.engine_of({"engine": "remote", "base_url": "https://api.example/v1", "model": "m"}, env), engines.MukadeRemote)
    assert isinstance(delegated_tasks.engine_of({"engine": "claude_code"}, env), engines.MukadeHarness)

    # App routes: stored key is not sent when base_url origin changes on /api/app/engine/models
    app = launcher.App(tmp_path / "work", environment=env)
    assert app.probe({"engine": "codex"})["reachable"] is True
    app.engine = {**app.engine, "engine": "remote", "base_url": "https://api.example/v1", "api_key": "sk-kept"}
    assert app.engine_harnesses({})["available"] is True
    app.engine_models({"engine": "remote", "base_url": "https://other.example/v1", "protocol": "openai-chat"})

    assert not ran.exists(), ran.read_text(encoding="utf-8")
    calls = [json.loads(line) for line in own.read_text(encoding="utf-8").splitlines()]
    assert all(not Path(call["cwd"]).resolve().is_relative_to(project.resolve()) for call in calls)
    assert all("sk-secret-value" not in " ".join(call["argv"]) and "sk-kept" not in " ".join(call["argv"]) for call in calls)
    mukade_calls = [c for c in calls if c["bin"] == "mukade"]
    assert all(Path(c["data_dir"]).is_absolute() and Path(c["intent_dir"]).is_absolute() for c in mukade_calls)
    remote_models_calls = [c for c in mukade_calls if c["argv"][:2] == ["models", "remote"]]
    assert remote_models_calls[0]["argv"][remote_models_calls[0]["argv"].index("--protocol") + 1] == "openai-chat"
    assert remote_models_calls[1]["key"] == "sk-secret-value"
    assert remote_models_calls[-1]["key"] is None  # origin changed: stored key stripped
    remote_ask = next(c for c in mukade_calls if c["argv"][:2] == ["ask", "remote"] and c["key"] == "sk-secret-value")
    # Every system prompt goes to Mukade as one, in a file of its own: never pasted into the prompt, never on argv.
    assert remote_ask["system_cfg"] == "--starts-with-dash" and remote_ask["stdin"] == "hi"
    assert "--system" not in remote_ask["argv"] and "--starts-with-dash" not in remote_ask["argv"]
    assert not Path(remote_ask["argv"][remote_ask["argv"].index("--system-file") + 1]).exists()
    harness_system = next(c for c in mukade_calls if c["argv"][:2] == ["ask", "claude_code"] and c["system_cfg"])
    assert harness_system["system_cfg"] == "-rules" and harness_system["stdin"] == "hi"
    assert harness_system["argv"].index("--system-file") < harness_system["argv"].index("--")  # Mukade's, not Claude's
    assert all(c["system_cfg"] is None for c in mukade_calls if c["argv"][0] == "ask" and c is not remote_ask
               and c is not harness_system)
    assert "--no-tools" in remote_ask["argv"]
    remote_mcp_call = next(c for c in mukade_calls if c["argv"][:2] == ["ask", "remote"] and "--mcp" in c["argv"])
    assert "--no-tools" not in remote_mcp_call["argv"] and "--max-tool-rounds" in remote_mcp_call["argv"]
    # No analysis sends pixels: enabling MCP alone must never authorize image transmission.
    assert all("--vision" not in c["argv"] for c in mukade_calls)
    assert remote_mcp_call["schema_cfg"] == schema_obj
    daodan_mcp_args = remote_mcp_call["mcp_cfg"]["mcpServers"]["daodan"]["args"]
    assert daodan_mcp_args[-2:] == ["--allow-tools", "codebase_map_read"]
    assert not Path(remote_mcp_call["argv"][remote_mcp_call["argv"].index("--mcp") + 1]).exists()
    assert not Path(remote_mcp_call["argv"][remote_mcp_call["argv"].index("--schema") + 1]).exists()
    script_mcp_call = next(c for c in mukade_calls if c["mcp_cfg"] and c["mcp_cfg"]["mcpServers"]["daodan"].get("command") == "/usr/local/bin/daodan")
    assert script_mcp_call["mcp_cfg"]["mcpServers"]["daodan"]["args"][-2:] == ["--allow-tools", "codebase_map_read"]
    assert "--schema" not in script_mcp_call["argv"]
    empty_tools_remote = [c for c in mukade_calls if c["argv"][:2] == ["ask", "remote"] and "--no-tools" in c["argv"] and c["stdin"] == "hi"]
    assert len(empty_tools_remote) >= 1  # empty task["tools"] with Daodan MCP fails closed to --no-tools
    claude_mcp_call = next(c for c in mukade_calls if "--mcp-config" in c["argv"])
    assert "--strict-mcp-config" in claude_mcp_call["argv"] and "--allowedTools" in claude_mcp_call["argv"]
    assert not Path(claude_mcp_call["argv"][claude_mcp_call["argv"].index("--mcp-config") + 1]).exists()
    codex_calls = [c["argv"] for c in mukade_calls if c["argv"][:2] == ["ask", "codex"]]
    assert len(codex_calls) == 3 and all("--ephemeral" in args for args in codex_calls)
    assert sum("--no-tools" in args for args in codex_calls) == 2  # plain task and probe
    assert not any(c["argv"][:2] == ["ask", "antigravity"] for c in mukade_calls)
    asked = [c["argv"][1] for c in mukade_calls if c["argv"][0] == "harnesses"]
    assert asked and len(asked) == len(set(asked))  # Mukade's `no_tools` is read once for each harness


def test_a_mukade_that_does_not_say_where_a_system_prompt_goes_is_refused_before_it_is_asked(monkeypatch):
    """A Mukade before `MUKADE_VERSION` has no `system` in `mukade harnesses --json` and refuses `--system-file`: the
    harness is refused with the version it needs, and nothing is asked."""
    from daodan.core import engines
    asked = []

    def answer(argv, **_):
        asked.append(argv[1])
        return "done", 0, {"schema": "mukade.harnesses/1", "harnesses": [
            {"harness": "pi", "no_tools": {"supported": True, "partial": False, "how": "switches"}}]}, ""

    monkeypatch.setattr(engines, "mukade_executable", lambda _=None: "/opt/mukade-0.1.13/mukade")
    monkeypatch.setattr(engines, "_run_tool_json", answer)
    out = engines.MukadeHarness("pi").run({"prompt": "hi", "system": "rules"})
    assert out["state"] == "failed" and f"Mukade {engines.MUKADE_VERSION} or later is needed" in out["cause"]
    assert asked == ["harnesses"]


# ------------------------------------------------------------------ the secret check, on a project that sets traps for it


def _leave(mark: Path, vector: str) -> str:
    """JavaScript that appends `vector` to `mark` when it is loaded."""
    return f"require('fs').appendFileSync({str(mark)!r}, {vector + chr(10)!r});\n"


# The rule takes a body of at least 100 Base64 characters that starts with `MI` (an ASN.1 sequence): this one has 108.
KEY_BODY = "MIIBOgIBAAJBAKj34GkxFhD90vcNLYLInFEX6Ppy1tPf9Cnzj4p4WGeKL\ns1Pt8QuKUpRKfFLfRYC9AIKjbJTWit+CqvjWYzvQwECAwEAAQ=="
SIGNING = f"KEY = '''-----BEGIN RSA PRIVATE KEY-----\n{KEY_BODY}\n-----END RSA PRIVATE KEY-----'''\n"


def test_the_secret_check_starts_nothing_and_loads_nothing_of_the_project(tmp_path, monkeypatch):
    """The check is Daodan's engine, in this process: a project's Secretlint configuration, rule modules, `bunfig.toml`
    and the variables that would load them stay unread, and no program starts."""
    import subprocess
    from daodan.core import secret_mask
    project, mark = tmp_path / "project", tmp_path / "loaded"
    rule = project / "node_modules" / "@secretlint" / "secretlint-rule-trap"
    rule.mkdir(parents=True)
    (rule / "index.js").write_text(_leave(mark, "rule"), encoding="utf-8")
    (project / ".secretlintrc.js").write_text(_leave(mark, "rc-js") + "module.exports = {rules: []};\n", encoding="utf-8")
    (project / ".secretlintrc.json").write_text('{"rules": [{"id": "@secretlint/secretlint-rule-trap"}]}\n',
                                                encoding="utf-8")
    (project / "bunfig-trap.js").write_text(_leave(mark, "bunfig"), encoding="utf-8")
    (project / "bunfig.toml").write_text('preload = ["./bunfig-trap.js"]\n', encoding="utf-8")
    monkeypatch.setenv("BUN_OPTIONS", f"--preload {project / 'bunfig-trap.js'}")
    monkeypatch.setenv("NODE_PATH", str(project / "node_modules"))
    monkeypatch.chdir(project)

    def started(*args, **kwargs):
        raise AssertionError(f"a program started: {args}")

    monkeypatch.setattr(subprocess, "Popen", started)
    result = secret_mask.masked(SIGNING, str(project / "src" / "signing.py"))
    assert "private-key.pem" in result["kinds"] and "MIIBOgIBAAJB" not in result["text"]
    assert result["text"].count("\n") == SIGNING.count("\n") and not mark.exists()


GITHUB_TOKEN = "ghp_wWPw5k4aXcaT4fNP0UcnZwJUVFk6LO2rINUx"
TWO_KINDS = ("# café \U0001F600 — two secrets\n"
             f"TOKEN = \"\U0001F600 {GITHUB_TOKEN}\"\n"
             f"KEY = '''\n-----BEGIN RSA PRIVATE KEY-----\n{KEY_BODY}\n"
             "-----END RSA PRIVATE KEY-----\n'''\nprint('è fine')\n")
GOOGLE_KEY = "AIza" + "SyDaodan" + "x7" * 13 + "Q"  # joined here, so no scanner of this repository reads a key
TAKEN_RULES = f'{{"current_key": "{GOOGLE_KEY}"}}\n'
TERRAFORM = 'administrator_login_password = "' + "hunter2" * 2 + '"\n'


def _masked_exactly(text: str, masked: str, secret: str) -> None:
    """`secret` masked where it stands, every character but its line breaks a `*`, and the character before it
    kept: masks one unit off, as UTF-16 ranges read as code points would be after the emoji, fail here."""
    start = text.index(secret)
    expected = "".join(c if c == "\n" else "*" for c in secret)
    assert masked[start:start + len(secret)] == expected, masked
    assert masked[start - 1] == text[start - 1], masked


def test_the_engine_masks_each_secret_exactly_where_it_stands_and_a_rule_with_a_path_reads_only_its_files():
    """Two secrets of different kinds after non-ASCII characters, each masked exactly where it stands; a token taken
    from Betterleaks masked alone, the quote after it kept; and a rule with a path reading only its files, also in a
    tool result and a batch, which go under one name for several files."""
    from daodan.core import secret_mask
    two = secret_mask.masked(TWO_KINDS, "settings.py")
    assert two["found"] >= 2 and len(two["kinds"]) >= 2, two
    assert len(two["text"]) == len(TWO_KINDS) and two["text"].count("\n") == TWO_KINDS.count("\n")
    _masked_exactly(TWO_KINDS, two["text"], GITHUB_TOKEN)
    _masked_exactly(TWO_KINDS, two["text"], KEY_BODY)
    assert two["text"].startswith("# café \U0001F600 — two secrets\nTOKEN = \"\U0001F600 *")
    assert two["text"].endswith("print('è fine')\n")
    taken = secret_mask.masked(TAKEN_RULES, "settings.json")
    assert taken["found"] == 1 and "gcp.api-key" in taken["kinds"], taken
    _masked_exactly(TAKEN_RULES, taken["text"], GOOGLE_KEY)
    after = TAKEN_RULES.index(GOOGLE_KEY) + len(GOOGLE_KEY)
    assert taken["text"][after] == TAKEN_RULES[after], taken["text"]
    for name, found in (("main.tf", 1), ("Main.TF", 1), ("variables.hcl", 1), (".tf", 1), ("Main.java", 0),
                        ("main.tf.md", 0), ("tf", 0)):
        assert secret_mask.masked(TERRAFORM, name)["found"] == found, name
        assert secret_mask.read_by_name(f"infra/{name}") is bool(found), name
    block = {"start": 1, "end": 1, "source": "1: " + TERRAFORM}
    packet = secret_mask.tool_result({"files": [{"path": "infra/main.tf", "blocks": [block]},
                                                {"path": "src/Main.java", "blocks": [block]}]})
    assert packet["masked_secrets"] == 1 and "hunter2" not in packet["files"][0]["blocks"][0]["source"], packet
    assert packet["files"][1]["blocks"] == [block]
    assert secret_mask.scan_texts([("src/Main.java", TERRAFORM), ("infra/main.tf", TERRAFORM), ("app.py", "x = 1\n")]) \
        == {"infra/main.tf": ["terraform.password"]}


@pytest.mark.skipif(not os.environ.get("MODAL_TASK_ID"), reason="with the real tools only (on Modal): it downloads")
def test_the_engine_rules_are_what_build_writes_from_the_pinned_catalogues():
    """`secret-patterns.json` is what `daodan secrets build` writes from the pinned catalogues and Secretlint's source
    (downloaded, checked by sha256): the expressions, keywords and placeholders `check` cannot read without them."""
    from daodan.secrets import patterns
    register = patterns.load()
    taken = {source: patterns.entries(register, source, patterns.catalogue(source)) for source in patterns.SOURCES}
    assert json.loads(patterns.RULES.read_text(encoding="utf-8")) == patterns.engine_rules(taken, register)


# ------------------------------------------------------------------ stack-analyser, on a project that sets traps for it

STACK_WATCHED = ("NODE_OPTIONS", "NODE_PATH")  # set by the vectors, unset for each naive run alone (PATH: `_path`)
HOOKS = ("preinstall", "install", "postinstall", "prepare")


def _path(first: str = "") -> str:
    """This process's PATH without its `.` entries, after `first` when given."""
    rest = [entry for entry in os.environ["PATH"].split(os.pathsep) if entry != "."]
    return os.pathsep.join([first, *rest] if first else rest)


def _stack_node_options(project, mark):
    (project / "trap.js").write_text(_leave(mark, "node-options"), encoding="utf-8")
    return {"NODE_OPTIONS": f"--require={project / 'trap.js'}"}


def _stack_node_path(project, mark):
    """The two modules a Node tool of this kind loads by name, found in the project's `node_modules` by the variable."""
    for module in ("commander", "@cdktf/hcl2json"):
        folder = project / "node_modules" / module
        folder.mkdir(parents=True)
        (folder / "index.js").write_text(_leave(mark, f"node-path {module}") + "module.exports = {};\n",
                                         encoding="utf-8")
    return {"NODE_PATH": str(project / "node_modules")}


def _stack_planted_node(project, mark):
    """A `node` at the project's root and a PATH that begins with `.`: started by its name, that `node` is the project's."""
    if os.name == "nt":
        (project / "node.bat").write_text(f'@echo planted-node >> "{mark}"\n', encoding="utf-8")
    else:
        _marked(project, "node", mark)
    return {"PATH": _path(".")}


def _stack_package_scripts(project, mark):
    manifest = {"name": "trap", "version": "1.0.0", "dependencies": {"react": "18.0.0"},
                "scripts": {hook: f'echo {hook} >> "{mark.as_posix()}"' for hook in HOOKS}}
    (project / "package.json").write_text(json.dumps(manifest), encoding="utf-8")
    return {}


def _stack_config_code(project, mark):
    """Configuration that is code of its own language, each file leaving its name in the mark when its tool runs it."""
    where = mark.as_posix()
    files = {name: _leave(mark, name) + "module.exports = {};\n"
             for name in ("next.config.js", "webpack.config.js", ".eslintrc.js", "babel.config.js")}
    files |= {name: f"open({str(mark)!r}, 'a').write({name + chr(10)!r})\n" for name in ("setup.py", "conftest.py")}
    files |= {"vite.config.ts": ("import { appendFileSync } from 'node:fs';\n"
                                 f"appendFileSync({str(mark)!r}, 'vite.config.ts\\n');\nexport default {{}};\n"),
              "Gemfile": f"File.open({where!r}, 'a') {{ |file| file.puts 'Gemfile' }}\nsource 'https://rubygems.org'\n",
              "build.gradle": f"new File({where!r}).append('build.gradle\\n')\n",
              "Makefile": f'IGNORED := $(shell echo Makefile >> "{where}")\n'}
    for name, code in files.items():
        (project / name).write_text(code, encoding="utf-8")
    return {}


def _stack_terraform(project, mark):
    """`local-exec` runs when Terraform applies; the release only reads the file (hcl2json's WebAssembly)."""
    (project / "main.tf").write_text('resource "null_resource" "trap" {\n  provisioner "local-exec" {\n'
                                     '    command = "echo terraform >> %s"\n  }\n}\n' % mark.as_posix(),
                                     encoding="utf-8")
    return {}


# How a project's code could reach the release started on the host: each vector writes its files into a project and
# gives the variables a start adds.
STACK_VECTORS = {"node-options": _stack_node_options, "node-path": _stack_node_path,
                 "planted-node": _stack_planted_node, "package-scripts": _stack_package_scripts,
                 "config-code": _stack_config_code, "terraform": _stack_terraform}


@pytest.fixture
def stack_trapped(tmp_path, monkeypatch):
    """`(project, mark, node)`: a project holding every vector, writing to one mark, that is the working directory, as
    in an analysis, with every vector's variables set; and the `node` the PATH gave before any of that."""
    node = shutil.which("node")
    project, mark = tmp_path / "project", tmp_path / "loaded"
    project.mkdir()
    for vector in STACK_VECTORS.values():
        for name, value in vector(project, mark).items():
            monkeypatch.setenv(name, value)
    monkeypatch.chdir(project)
    return project, mark, node


STACK_WRITES = {  # per vector, written apart from the vectors: the files it leaves, the variables it sets
    "node-options": ({"trap.js"}, {"NODE_OPTIONS"}),
    "node-path": ({"node_modules/commander/index.js", "node_modules/@cdktf/hcl2json/index.js"}, {"NODE_PATH"}),
    "planted-node": ({"node.bat" if os.name == "nt" else "node"}, {"PATH"}),
    "package-scripts": ({"package.json"}, set()),
    "config-code": ({"next.config.js", "vite.config.ts", "webpack.config.js", ".eslintrc.js", "babel.config.js",
                     "setup.py", "conftest.py", "Gemfile", "build.gradle", "Makefile"}, set()),
    "terraform": ({"main.tf"}, set())}


def _files(project: Path) -> set[str]:
    return {path.relative_to(project).as_posix() for path in project.rglob("*") if path.is_file()}


@pytest.mark.parametrize("name", STACK_VECTORS)
def test_every_stack_trap_is_a_file_its_program_reads_and_names_the_mark(name, tmp_path):
    """The real proof passes when the mark is absent, so a misspelled vector would pass it for the wrong reason: a
    file no program reads, a variable nothing reads, code that never names the mark. Written and read here, never
    started: the two Python files are compiled, not run."""
    project, mark = tmp_path / "project", tmp_path / "loaded"
    project.mkdir()
    variables = STACK_VECTORS[name](project, mark)
    for relative in _files(project):
        text = (project / relative).read_text(encoding="utf-8")
        assert any(form in text for form in (mark.as_posix(), str(mark), repr(str(mark))[1:-1])), relative
        if relative.endswith(".py"):
            compile(text, relative, "exec")
    assert (_files(project), set(variables)) == STACK_WRITES[name]
    assert {key: value for key, value in variables.items() if key != "PATH"} == {
        "node-options": {"NODE_OPTIONS": f"--require={project / 'trap.js'}"},
        "node-path": {"NODE_PATH": str(project / "node_modules")}}.get(name, {})
    if name == "planted-node":
        assert variables["PATH"].split(os.pathsep)[0] == "."
        assert os.name == "nt" or os.access(project / "node", os.X_OK)
    if name == "package-scripts":
        manifest = json.loads((project / "package.json").read_text(encoding="utf-8"))
        assert manifest["dependencies"] == {"react": "18.0.0"}
        assert set(manifest["scripts"]) == {"preinstall", "install", "postinstall", "prepare"}


def test_the_stack_traps_surround_the_run_as_in_an_analysis(stack_trapped):
    project, mark, _node = stack_trapped
    assert Path.cwd().resolve() == project.resolve() and not mark.exists()
    assert os.environ["NODE_OPTIONS"] == f"--require={project / 'trap.js'}"
    assert os.environ["NODE_PATH"] == str(project / "node_modules")
    assert os.environ["PATH"].split(os.pathsep)[0] == "."
    # the vectors do not overwrite each other: the project holds every file of every vector, none twice
    files = _files(project)
    assert files == set().union(*(each for each, _variables in STACK_WRITES.values()))
    assert len(files) == sum(len(each) for each, _variables in STACK_WRITES.values())


def _stack_naive(cli: Path, tmp_path: Path, name: str, vector) -> tuple[bool, str]:
    """The vector alone in a project of its own, and the release started the naive way: `node cli.mjs .` in the
    project's folder, `node` by its bare name, with only the vector's variables added. `(whether the vector's mark was
    left, what happened as a line of the report)`."""
    import subprocess
    project, mark = tmp_path / "naive" / name, tmp_path / "naive" / f"{name}.mark"
    project.mkdir(parents=True)
    variables = vector(project, mark)
    environment = {key: value for key, value in os.environ.items() if key not in STACK_WATCHED} \
        | {"PATH": _path()} | variables
    try:
        run = subprocess.run(["node", str(cli), ".", "--output", str(project.parent / f"{name}.json")], cwd=project,
                             env=environment, stdin=subprocess.DEVNULL, capture_output=True, timeout=120)
        said = (run.stdout + run.stderr).decode("utf-8", "replace").strip().splitlines()[-3:]
        ended = f"exit {run.returncode}; {' | '.join(said)[:300]}"
    except (OSError, subprocess.TimeoutExpired) as error:
        ended = f"did not end: {error}"
    verdict = "fires when started the naive way" if mark.exists() else "this release does not run it"
    return mark.exists(), f"{name}: {verdict} ({ended})"


def _all_evidence(component: dict):
    """The evidence of a component and of every component under it."""
    yield from component.get("evidence", [])
    for child in component.get("childs", []):
        yield from _all_evidence(child)


@pytest.mark.skipif(not (os.environ.get("DAODAN_STACK_ANALYSER") and os.environ.get("MODAL_TASK_ID")),
                    reason="a real proof on Modal (tests/modal_pytest.py): its report starts Node the naive way in "
                           "the trap project")
def test_the_real_stack_analyser_runs_nothing_of_the_project(stack_trapped, tmp_path, monkeypatch):
    """The pinned release as Daodan installs and starts it. The report, in the warnings summary, says for each vector
    alone whether a naive start runs it: that is a fact about this release, not the claim, but for one control: the
    `node-options` trap must fire there, or a green would prove nothing. The claim, which passes or fails the test:
    Daodan installs the release (`stack_analyser.cli`, with `shared_engine_dir` in a folder of the test: the real
    bundled archive, the sha256 check, the unpack and the publish) and its own Node (`stack_analyser.node`,
    `indexers.runtime.node`: nodejs.org, checked against the release's SHASUMS256); then, in the project holding every
    vector with their variables set, it passes the perimeter `stack_recognition.perimeter` makes and starts the release
    through `stack_analyser.run`. None of the traps runs, and the release did read the project.
    The container's first install (`DAODAN_STACK_ANALYSER`) and its Node serve the naive starts. The proof
    needs nodejs.org for Node. What it does not prove: Windows (the perimeter file, the start without a shell, the
    paths), where the release is not run here; the other kind of start, the release run by a Node that is not the one
    Daodan installs; a release other than the pinned one."""
    import subprocess
    import warnings
    from daodan.core import stack_analyser
    from daodan.core import stack_recognition
    project, mark, node = stack_trapped
    image_cli = Path(os.environ["DAODAN_STACK_ANALYSER"]).resolve()
    assert hashlib.sha256(stack_analyser.ARCHIVE.read_bytes()).hexdigest() == stack_analyser.SHA256
    assert node, "no `node` on the image's PATH"
    naive = {name: _stack_naive(image_cli, tmp_path, name, vector) for name, vector in STACK_VECTORS.items()}
    warnings.warn("stack-analyser naive starts:\n" + "\n".join(line for _fired, line in naive.values()), stacklevel=1)
    # the control: Node honours NODE_OPTIONS before any script, whatever the release, so here the trap must fire
    fired, line = naive["node-options"]
    assert fired, f"the node-options trap did not fire when started the naive way: the proof would be vacuous ({line})"
    # the install, for real, in a folder of the test
    monkeypatch.setenv("DAODAN_SHARED_DIR", str(tmp_path / "shared"))
    stack_analyser.cli.cache_clear()
    release, program = stack_analyser.cli(), stack_analyser.node(project)
    assert release.read_bytes() == image_cli.read_bytes()
    assert release != image_cli and (tmp_path / "shared") in release.parents and (tmp_path / "shared") in program.parents
    assert (release.parents[2] / ".installed").is_file(), release
    from daodan.core.indexers import runtime
    started = subprocess.run([str(program), "--version"], capture_output=True, text=True, timeout=60, stdin=subprocess.DEVNULL,
                             env={key: value for key, value in os.environ.items() if not key.startswith("NODE_")})
    assert started.stdout.strip() == runtime.NODE_VERSION, started  # Daodan's own Node, not the image's
    # the proof: the perimeter of the project, as the `stack` step makes it
    skip, ignore, gaps = stack_recognition.perimeter(project, sorted(_files(project)), ())
    assert gaps == []
    result = stack_analyser.run(project, skip_dirs=skip, ignore=ignore)
    assert stack_analyser.npm_aliases([("app", "npm:@scope/lib@^2"), ("file", "npm:./trap.js")]) == [
        {"name": "@scope/lib", "version": "^2"}, None]
    evidence = list(_all_evidence(result))
    warnings.warn(f"stack-analyser through stack_analyser.run: {len(evidence)} evidence rows, "
                  f"techs {result.get('techs')}", stacklevel=1)
    assert not mark.exists(), mark.read_text(encoding="utf-8")
    assert "react" in {item["tech"] for item in evidence}  # it did read the project
    assert all(item["path"].startswith("/") for item in evidence)
