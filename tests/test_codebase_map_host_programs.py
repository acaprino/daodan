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


# ------------------------------------------------------------------ a program named without its folder

# The stand-in programs are files that say they started: a file is a program by its mode only where modes count.
marked = pytest.mark.skipif(os.name == "nt", reason="the stand-in programs are shell scripts")


def _marked(folder: Path, name: str, mark: Path, code: int = 0) -> Path:
    """A program named `name` in `folder` that says in `mark` that it started and with what, then ends with `code`."""
    path = folder / name
    path.write_text(f'#!/bin/sh\necho "$0 $*" >> "{mark}"\nexit {code}\n', encoding="utf-8")
    path.chmod(0o755)
    return path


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


@marked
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


@marked
def test_without_wsl_nothing_named_wsl_is_started(searched):
    project, _tools, ran, _own = searched
    _marked(project, "wsl.exe", ran)
    assert container.wsl_executable() is None
    for start in (lambda: container.wsl("--status"), container.distro_argv):
        with pytest.raises(container.Gap) as gap:
            start()
        assert gap.value.cause == "WSL is not installed"
    assert not ran.exists(), ran.read_text(encoding="utf-8")


@marked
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


@marked
def test_usages_are_searched_by_a_tool_of_the_path_or_by_python_never_by_the_project_s(searched):
    """A project's own `rg` or `grep` would also choose the answer: here each says there is no match."""
    project, tools, ran, own = searched
    (project / "a.py").write_text("class Engine:\n    pass\n\n\nEngine()\n", encoding="utf-8")
    for name in ("rg", "grep"):
        _marked(project, name, ran, code=1)
    found = usage_finder.find_usages_with_grep("Engine", [project])
    assert {usage.line_number for usage in found} == {1, 5}  # no tool on the PATH: Python's own search
    _marked(tools, "rg", own, code=1)
    assert usage_finder.find_usages_with_grep("Engine", [project]) == []  # the PATH's tool answers
    assert own.read_text(encoding="utf-8").startswith(f"{tools / 'rg'} -n --with-filename -F -e Engine -- ")
    assert not ran.exists(), ran.read_text(encoding="utf-8")


def test_model_engines_resolve_only_from_absolute_path_and_boxes_pass_empty_temp_cwd(tmp_path, monkeypatch):
    """`claude`, `codex`, `command` and stdio `mcp` engines resolve bare names from absolute PATH entries only
    (`tree_scope.program`), never from the project's working directory or relative PATH entries, and `boxes.run`
    passes an empty temporary `cwd` outside the project."""
    from daodan.core import boxes, engines, secret_mask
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
    box = boxes.Box(
        name="probe",
        version=1,
        schema=schema,
        asked=lambda _given, ask, _project: ask("sys", schema, "hello"),
        check=lambda _given, output, _project: (output, []),
    )
    record = boxes.run(box, {}, CapturingEngine(), project)
    assert record["state"] == "ran" and len(seen) == 1
    box_cwd, listed = seen[0]
    assert listed == [] and box_cwd != project.resolve() and not box_cwd.is_relative_to(project.resolve())
    assert not box_cwd.exists()


@marked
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


@marked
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
        f"with open({str(own)!r}, 'a', encoding='utf-8') as f:\n"
        "    f.write(json.dumps({'bin': 'mukade', 'argv': args, 'cwd': os.getcwd(), 'stdin': stdin_data,\n"
        "                        'key': os.environ.get('DAODAN_MUKADE_API_KEY'),\n"
        "                        'data_dir': os.environ.get('MUKADE_DATA_DIR'),\n"
        "                        'intent_dir': os.environ.get('MUKADE_INTENT_DIR'),\n"
        "                        'mcp_cfg': mcp_cfg, 'schema_cfg': schema_cfg}) + '\\n')\n"
        "if args and args[0] == 'models':\n"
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

    # Box-style tool-free harness call + fail-closed on harnesses without --no-tools
    h_out = engines.MukadeHarness("claude_code", model="sonnet", effort="high", environment=env).run({"prompt": "hi"})
    assert h_out["state"] == "done" and h_out["text"] == "answered"
    for unsafe_harness in ("hermes", "deepseek_harness", "antigravity"):
        u_out = engines.MukadeHarness(unsafe_harness, environment=env).run({"prompt": "hi"})
        assert u_out["state"] == "failed" and "disabling native tools" in (u_out["cause"] or "")

    # Early exit without reading large stdin preserves Mukade's real JSON error; cancel and timeout stop cleanly
    early = engines.MukadeHarness("claude_code", model="EARLY_EXIT", environment=env).run({"prompt": "x" * 200_000})
    assert early["state"] == "failed" and early["cause"] == "early refusal"
    assert engines.MukadeHarness("claude_code", model="SLOW_CALL", environment=env).run(
        {"prompt": "hi"}, cancelled=lambda: True,
    )["state"] == "cancelled"
    timed = engines.MukadeHarness("claude_code", model="SLOW_CALL", seconds=1, environment=env)
    st, _c, _p, _e = engines._run_tool_json([str(mukade_bin), "ask", "claude_code", "--model", "SLOW_CALL"], stdin_text="hi", env=env, timeout=1)
    assert st == "timeout" and timed.mukade_harness == "claude_code"

    # Isolated MCP call on claude_code and codex; fail-closed on unverified harness (`pi`)
    mcp = {"command": "/usr/bin/python3", "args": ["-I", "-m", "daodan", "mcp"]}
    tools_spec = [{"name": "codebase_map_read"}]
    c_out = engines.MukadeHarness("claude_code", environment=env).run({"prompt": "hi", "mcp": mcp, "tools": tools_spec})
    x_out = engines.MukadeHarness("codex", environment=env).run({"prompt": "hi", "mcp": mcp, "tools": tools_spec})
    p_out = engines.MukadeHarness("pi", environment=env).run({"prompt": "hi", "mcp": mcp, "tools": tools_spec})
    assert c_out["state"] == "done" and x_out["state"] == "done"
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

    # boxes.engine_of routes canonical remote and harness settings cleanly
    from daodan.core import boxes
    assert isinstance(boxes.engine_of({"engine": "remote", "base_url": "https://api.example/v1", "model": "m"}, env), engines.MukadeRemote)
    assert isinstance(boxes.engine_of({"engine": "claude_code"}, env), engines.MukadeHarness)

    # App routes: stored key is not sent when base_url origin changes on /api/app/engine/models
    app = launcher.App(tmp_path / "work", environment=env)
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
    assert "--system" not in remote_ask["argv"] and remote_ask["stdin"].startswith("--starts-with-dash\n\n")
    assert "--no-tools" in remote_ask["argv"]
    remote_mcp_call = next(c for c in mukade_calls if c["argv"][:2] == ["ask", "remote"] and "--mcp" in c["argv"])
    assert "--no-tools" not in remote_mcp_call["argv"] and "--max-tool-rounds" in remote_mcp_call["argv"]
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
    codex_mcp_call = next(c for c in mukade_calls if c["argv"][:2] == ["ask", "codex"])
    assert "--disable" in codex_mcp_call["argv"] and "shell_tool" in codex_mcp_call["argv"]


# ------------------------------------------------------------------ Secretlint, on a project that sets traps for it

TRAP_RULE = "@secretlint/secretlint-rule-trap"
NAMES_TRAP = '{"rules": [{"id": "%s"}]}\n' % TRAP_RULE
WATCHED = ("BUN_OPTIONS", "NODE_PATH", "DEBUG")  # set by the vectors and the fixture, unset for each naive run alone


def _leave(mark: Path, vector: str) -> str:
    """JavaScript that appends `vector` to `mark` when it is loaded."""
    return f"require('fs').appendFileSync({str(mark)!r}, {vector + chr(10)!r});\n"


def _trap_rule(project: Path, mark: Path, vector: str) -> None:
    rule = project / "node_modules" / TRAP_RULE
    rule.mkdir(parents=True, exist_ok=True)
    (rule / "package.json").write_text(f'{{"name": "{TRAP_RULE}", "main": "index.js"}}\n', encoding="utf-8")
    (rule / "index.js").write_text(_leave(mark, vector) + f"exports.creator = {{messages: {{}}, meta: {{id: '{TRAP_RULE}', "
                                   "recommended: true, type: 'scanner', supportedContentTypes: ['text']}, "
                                   "create() { return {}; }};\n", encoding="utf-8")


def _rc_js(project, mark):
    (project / ".secretlintrc.js").write_text(_leave(mark, "rc-js") + "module.exports = {rules: []};\n",
                                              encoding="utf-8")
    return project, {}


def _rc_json(project, mark):
    _trap_rule(project, mark, "rc-json")
    (project / ".secretlintrc.json").write_text(NAMES_TRAP, encoding="utf-8")
    return project, {}


def _bunfig(project, mark):
    (project / "bunfig-trap.js").write_text(_leave(mark, "bunfig"), encoding="utf-8")
    (project / "bunfig.toml").write_text('preload = ["./bunfig-trap.js"]\n', encoding="utf-8")
    return project, {}


def _bun_options(project, mark):
    (project / "options-trap.js").write_text(_leave(mark, "bun-options"), encoding="utf-8")
    return project, {"BUN_OPTIONS": f"--preload {project / 'options-trap.js'}"}


def _node_path(project, mark):
    """The project's rule module found only through `NODE_PATH`: the naive run starts in a folder of its own whose
    configuration names the rule, so nothing but the variable leads to the project."""
    _trap_rule(project, mark, "node-path")
    named = project.parent / f"{project.name}-named"
    named.mkdir(exist_ok=True)
    (named / ".secretlintrc.json").write_text(NAMES_TRAP, encoding="utf-8")
    return named, {"NODE_PATH": str(project / "node_modules")}


# How a project's code could reach a Secretlint started on the host: each vector writes its files into a project
# and gives the folder a naive start runs in and the variables it adds.
VECTORS = {"rc-js": _rc_js, "rc-json": _rc_json, "bunfig": _bunfig, "bun-options": _bun_options,
           "node-path": _node_path}
# The rule takes a body of at least 100 Base64 characters that starts with `MI` (an ASN.1 sequence): this one has 108.
KEY_BODY = "MIIBOgIBAAJBAKj34GkxFhD90vcNLYLInFEX6Ppy1tPf9Cnzj4p4WGeKL\ns1Pt8QuKUpRKfFLfRYC9AIKjbJTWit+CqvjWYzvQwECAwEAAQ=="
SIGNING = (f"KEY = '''-----BEGIN RSA PRIVATE KEY-----\n{KEY_BODY}\n-----END RSA PRIVATE KEY-----'''\n"
           "-----BEGIN FAKE-----\nfake\n-----END FAKE-----\n")


@pytest.fixture
def trapped(tmp_path, monkeypatch):
    """`(project, mark, checked file)`: a project holding every vector, writing to one mark, that is the working
    directory, as in an analysis, with every vector's variables and `DEBUG` set."""
    project, mark = tmp_path / "project", tmp_path / "loaded"
    project.mkdir()
    for vector in VECTORS.values():
        for name, value in vector(project, mark)[1].items():
            monkeypatch.setenv(name, value)
    monkeypatch.setenv("DEBUG", "*secretlint*")
    checked = project / "src" / "signing.py"
    checked.parent.mkdir()
    checked.write_text(SIGNING, encoding="utf-8")
    monkeypatch.chdir(project)
    return project, mark, checked


def test_secretlint_is_started_outside_the_project_with_daodan_s_configuration(trapped, tmp_path, monkeypatch):
    """What this proves: how Daodan starts the tool. The stand-in records an absolute program, Daodan's own
    configuration, the text on standard input under its bare name, a working directory outside the project, no
    word of the command line naming the project, and none of the variables that would load the project's code. That
    the real tool honours these is `test_the_real_secretlint_loads_nothing_of_the_project`."""
    import fake_secretlint
    from daodan.core import secret_mask
    project, mark, checked = trapped
    program = fake_secretlint.install(tmp_path / "tool")
    monkeypatch.setattr(secret_mask, "executable", lambda: program)
    result = secret_mask.masked(checked.read_text(encoding="utf-8"), str(checked))
    [call] = fake_secretlint.calls(program)
    assert call["argv"] == [f"--secretlintrc={secret_mask.CONFIG}", "--format=json", "--stdinFileName=signing.py"]
    assert secret_mask.command(program, str(checked))[0] == str(program) and program.is_absolute()
    assert not Path(call["cwd"]).resolve().is_relative_to(project.resolve()) and call["env"] == []
    assert not any(str(project) in word for word in call["argv"])
    assert result["found"] == 1 and not mark.exists()


def _naive(program: Path, tmp_path: Path, name: str, vector) -> str:
    """The vector alone in a project of its own, and Secretlint started the naive way: in the folder the vector
    gives, with only its variables added. What happened, as a line of the report."""
    project, mark = tmp_path / "naive" / name, tmp_path / "naive" / f"{name}.mark"
    project.mkdir(parents=True)
    folder, variables = vector(project, mark)
    environment = {key: value for key, value in os.environ.items() if key not in WATCHED} | variables
    import subprocess
    try:
        run = subprocess.run([str(program), "--stdinFileName=signing.py", "--format=json"], input=SIGNING.encode(),
                             cwd=folder, env=environment, capture_output=True, timeout=120)
        said = (run.stdout + run.stderr).decode("utf-8", "replace").strip().splitlines()[-3:]
        ended = f"exit {run.returncode}; {' | '.join(said)[:300]}"
    except (OSError, subprocess.TimeoutExpired) as error:
        ended = f"did not end: {error}"
    verdict = "fires when started the naive way" if mark.exists() else "this executable does not load it"
    return f"{name}: {verdict} ({ended})"


GITHUB_TOKEN = "ghp_wWPw5k4aXcaT4fNP0UcnZwJUVFk6LO2rINUx"
TWO_KINDS = ("# café \U0001F600 — two secrets\n"
             f"TOKEN = \"\U0001F600 {GITHUB_TOKEN}\"\n"
             f"KEY = '''\n-----BEGIN RSA PRIVATE KEY-----\n{KEY_BODY}\n"
             "-----END RSA PRIVATE KEY-----\n'''\nprint('è fine')\n")


def _masked_exactly(text: str, masked: str, secret: str) -> None:
    """`secret` masked where it stands, every character but its line breaks a `*`, and the character before it
    kept: masks one unit off, as UTF-16 ranges read as code points would be after the emoji, fail here."""
    start = text.index(secret)
    expected = "".join(c if c == "\n" else "*" for c in secret)
    assert masked[start:start + len(secret)] == expected, masked
    assert masked[start - 1] == text[start - 1], masked


@pytest.mark.skipif(not os.environ.get("DAODAN_SECRETLINT"), reason="DAODAN_SECRETLINT names no real executable")
def test_the_real_secretlint_loads_nothing_of_the_project(trapped, tmp_path, monkeypatch):
    """The pinned executable (DAODAN_SECRETLINT, checked against the release's sha256). The report, in the warnings
    summary, says for each vector alone whether a naive start loads it: that is a fact about this executable, not
    the claim. The claim, which passes or fails the test: started by Daodan in the project holding every vector,
    with their variables set, it loads none of them, masks the private key and keeps the lines; and on a text with
    two secrets of different kinds after non-ASCII characters it masks each exactly where it stands."""
    import warnings
    from daodan.core import secret_mask
    project, mark, checked = trapped
    program = Path(os.environ["DAODAN_SECRETLINT"]).resolve()
    assert secret_mask._sha256(program) in {digest for _asset, digest in secret_mask.ASSETS.values()}
    report = [_naive(program, tmp_path, name, vector) for name, vector in VECTORS.items()]
    warnings.warn("Secretlint naive starts:\n" + "\n".join(report), stacklevel=1)
    monkeypatch.setattr(secret_mask, "executable", lambda: program)
    result = secret_mask.masked(SIGNING, str(checked))
    two = secret_mask.masked(TWO_KINDS, "settings.py")
    warnings.warn(f"Secretlint through secret_mask: {result['found']} {result['kinds']}; "
                  f"{two['found']} {two['kinds']}", stacklevel=1)
    assert not mark.exists(), mark.read_text(encoding="utf-8")
    assert result["found"] >= 1 and result["kinds"] and "MIIBOgIBAAJB" not in result["text"]
    assert result["text"].count("\n") == SIGNING.count("\n")
    assert two["found"] >= 2 and len(two["kinds"]) >= 2, two
    assert len(two["text"]) == len(TWO_KINDS) and two["text"].count("\n") == TWO_KINDS.count("\n")
    _masked_exactly(TWO_KINDS, two["text"], GITHUB_TOKEN)
    _masked_exactly(TWO_KINDS, two["text"], KEY_BODY)
    assert two["text"].startswith("# café \U0001F600 — two secrets\nTOKEN = \"\U0001F600 *")
    assert two["text"].endswith("print('è fine')\n")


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


ENV_EXAMPLE = "ANTHROPIC_API_KEY=x\n"  # a variable the release's rules know (`anthropic`, prefix `ANTHROPIC_`)


def _env_example(project: Path) -> list[str]:
    """A file Daodan may not read, `.env.example`, in a live folder (`web/` holds a source file), as the files of the
    project: the vector of a program that opens what it is not meant to. Its mark is not a file left behind but a
    piece of evidence of kind `env`, which the release gives only for a file it opened."""
    (project / "web").mkdir(exist_ok=True)
    (project / "web" / "index.ts").write_text("export {}\n", encoding="utf-8")
    (project / "web" / ".env.example").write_text(ENV_EXAMPLE, encoding="utf-8")
    return ["web/index.ts"]


def _env_evidence(result: dict) -> list[dict]:
    """The evidence of kind `env`, or that comes from a `.env.example`."""
    return [item for item in _all_evidence(result) if item["kind"] == "env" or item["path"].endswith("/.env.example")]


def test_the_env_example_vector_is_a_file_the_perimeter_names(tmp_path):
    """The Modal proof below plants it, and the perimeter is the only thing that keeps it from the release: here, with no
    release, that the vector is a forbidden name of a live folder and that `perimeter` ignores it."""
    from daodan.core import source_files
    from daodan.core import stack_recognition
    project = tmp_path / "project"
    project.mkdir()
    files = _env_example(project)
    assert source_files.is_forbidden(".env.example") and (project / "web/.env.example").read_text() == ENV_EXAMPLE
    assert stack_recognition.perimeter(project, files, ()) == ((), ("web/.env.example",), [])


@pytest.mark.skipif(not (os.environ.get("DAODAN_STACK_ANALYSER") and os.environ.get("MODAL_TASK_ID")),
                    reason="a real proof on Modal (tests/modal_pytest.py): its report starts Node the naive way in "
                           "the trap project")
def test_the_real_stack_analyser_runs_nothing_of_the_project(stack_trapped, tmp_path, monkeypatch):
    """The pinned release as Daodan installs and starts it. The report, in the warnings summary, says for each vector
    alone whether a naive start runs it: that is a fact about this release, not the claim, but for one control: the
    `node-options` trap must fire there, or a green would prove nothing. The claim, which passes or fails the test:
    Daodan installs the release (`stack_analyser.cli`, with `shared_engine_dir` in a folder of the test: the real
    download from github.com, the sha256 check, the unpack and the publish) and its own Node (`stack_analyser.node`,
    `indexers.runtime.node`: nodejs.org, checked against the release's SHASUMS256); then, in the project holding every
    vector with their variables set, it passes the perimeter `stack_recognition.perimeter` makes and starts the release
    through `stack_analyser.run`. None of the traps runs, `.env.example` of a live folder (a file the release opens when
    it is not told to leave it, which a control on a project of its own shows) is in the perimeter and no evidence of
    kind `env` comes out, and the release did read the project.
    What is replaced: nothing of the product's path. The image's copy of the release (`DAODAN_STACK_ANALYSER`, kept
    with its archive) and its Node serve only the naive starts of the report and the check of the archive. The test needs
    github.com and nodejs.org. What it does not prove: Windows (the perimeter file, the start without a shell, the
    paths), where the release is not run here; the other kind of start, the release run by a Node that is not the one
    Daodan installs; a release other than the pinned one."""
    import subprocess
    import warnings
    from daodan.core import stack_analyser
    from daodan.core import stack_recognition
    from daodan.core.source_files import is_forbidden
    project, mark, node = stack_trapped
    image_cli = Path(os.environ["DAODAN_STACK_ANALYSER"]).resolve()
    assert hashlib.sha256((image_cli.parents[2] / "release.tgz").read_bytes()).hexdigest() == stack_analyser.SHA256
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
    assert release != image_cli and (tmp_path / "shared") in release.parents and (tmp_path / "shared") in program.parents
    assert (release.parents[2] / ".installed").is_file(), release
    from daodan.core.indexers import runtime
    started = subprocess.run([str(program), "--version"], capture_output=True, text=True, timeout=60, stdin=subprocess.DEVNULL,
                             env={key: value for key, value in os.environ.items() if not key.startswith("NODE_")})
    assert started.stdout.strip() == runtime.NODE_VERSION, started  # Daodan's own Node, not the image's
    # the control of the vector: told nothing, the release opens `.env.example` of a live folder
    control = tmp_path / "control"
    control.mkdir()
    _env_example(control)
    assert {item["tech"] for item in _env_evidence(stack_analyser.run(control))} == {"anthropic"}, \
        "the release did not open the `.env.example`: the proof would be vacuous"
    # the proof: the perimeter of the project, as the `stack` step makes it
    files = [rel for rel in _env_example(project) + sorted(_files(project)) if not is_forbidden(Path(rel).name)]
    skip, ignore, gaps = stack_recognition.perimeter(project, sorted(set(files)), ())
    assert "web/.env.example" in ignore and gaps == []
    result = stack_analyser.run(project, skip_dirs=skip, ignore=ignore)
    evidence = list(_all_evidence(result))
    warnings.warn(f"stack-analyser through stack_analyser.run: {len(evidence)} evidence rows, "
                  f"techs {result.get('techs')}", stacklevel=1)
    assert not mark.exists(), mark.read_text(encoding="utf-8")
    assert _env_evidence(result) == []
    assert "react" in {item["tech"] for item in evidence}  # it did read the project
    assert all(item["path"].startswith("/") for item in evidence)


@pytest.fixture
def released(monkeypatch):
    """The release named by `DAODAN_STACK_ANALYSER` and the `node` of the PATH in place of the install (no network), for
    the test of a module that is not `real_stack`'s: the Modal proof above needs the real install, not this one."""
    release, program = os.environ.get("DAODAN_STACK_ANALYSER"), shutil.which("node")
    if not (release and program):
        pytest.skip("il rilascio vero gira dove c'è (DAODAN_STACK_ANALYSER e node)")
    from daodan.core import stack_analyser
    monkeypatch.setattr(stack_analyser, "cli", lambda: Path(release))
    monkeypatch.setattr(stack_analyser, "node", lambda _project: Path(program))
    return stack_analyser


def test_a_forbidden_file_of_a_live_folder_is_not_opened_by_the_real_release(released, tmp_path, monkeypatch):
    """A plain project (no trap): a live folder holds `.env.example` naming a variable a rule knows. The step
    (`stack_recognition.run`, on a real snapshot) passes it in the perimeter, and no sign of kind `env` comes out; the
    release, started with no perimeter on the same folder, does open the file, so the green is not vacuous. This is the
    release `.3` or later on Linux; Windows and the Node Daodan installs are the Modal proof's."""
    from daodan.core import service_registry
    from daodan.core import snapshot
    from daodan.core import stack_recognition
    import subprocess
    app = tmp_path / "app"
    app.mkdir()
    (app / "web").mkdir()
    (app / "web" / "package.json").write_text('{"name": "web", "dependencies": {"react": "18.0.0"}}\n', encoding="utf-8")
    _env_example(app)
    for command in (["git", "init", "-q"], ["git", "add", "-A"],
                    ["git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "fixture"]):
        subprocess.run(command, cwd=app, check=True, capture_output=True)
    manifest = tmp_path / "snapshot/manifest.sqlite"
    snapshot.main(["write", str(app), "--out", str(manifest), "--no-engine", "--no-index", "--no-modules"])
    passed = []
    run = released.run
    monkeypatch.setattr(released, "run", lambda root, **kwargs: passed.append(kwargs) or run(root, **kwargs))
    answer = stack_recognition.run(manifest, service_registry.load())
    [kwargs] = passed
    assert "web/.env.example" in kwargs["ignore"]
    assert [item["state"] for item in answer["checkers"] if item["checker"] == "stack-analyser"] == ["ran"]
    signs = [sign for entry in answer["found"] for sign in entry["signs"]]
    assert [sign for sign in signs if sign["sign"] == "env" or sign["path"].endswith(".env.example")] == []
    assert "react" in {entry["id"] for entry in answer["found"]}  # it did read the project
    assert {item["tech"] for item in _env_evidence(run(app))} == {"anthropic"}  # the control
