"""The bundled Mercury installs on first use, checked by its sha256, and starts outside the analysed
project (AGENTS.md): no path into the project but its argument, no `NODE_` variable of the caller.

The stand-in `fake_stack_analyser` takes the place of Node; no test needs Node, the network or a container. That the
real release runs nothing of a project is proved on the real tool, not here.

    python -B -m pytest -q -p no:cacheprovider tests/test_codebase_map_stack_analyser.py
"""
from __future__ import annotations

import ctypes
import hashlib
import http.client
import io
import json
import os
import shutil
import sys
import tarfile
import tempfile
from pathlib import Path

import pytest

from daodan.core import container  # noqa: E402
from daodan.core import engine_tools  # noqa: E402
import fake_stack_analyser  # noqa: E402
from daodan.core import stack_analyser  # noqa: E402
from daodan.core.indexers import runtime  # noqa: E402


@pytest.fixture
def started(tmp_path, monkeypatch):
    """`(project, program, cli)`: a project, the stand-in as Node, and a path for the release's program."""
    project = tmp_path / "project"
    project.mkdir()
    program = fake_stack_analyser.install(tmp_path / "tool")
    cli = tmp_path / "release" / "package" / "dist" / "cli.mjs"
    monkeypatch.setattr(stack_analyser, "node", lambda _project: program)
    monkeypatch.setattr(stack_analyser, "cli", lambda: cli)
    return project, program, cli


def test_the_recognizer_is_started_outside_the_project_without_the_caller_s_node_variables(started, monkeypatch):
    project, program, cli = started
    monkeypatch.setenv("NODE_OPTIONS", f"--require {project / 'trap.js'}")
    monkeypatch.setenv("NODE_PATH", str(project / "node_modules"))
    result = stack_analyser.run(project, skip_dirs=(), ignore=("gen",))
    [call] = fake_stack_analyser.calls(program)
    assert call["argv"][0] == f"--max-old-space-size={stack_analyser.MAX_HEAP_MIB}"
    assert Path(call["argv"][1]) == cli and cli.is_absolute() and program.is_absolute()
    assert call["argv"][2] == str(project.resolve()) and "--evidence-only" in call["argv"]
    assert not {"--declarations", "--skip-dirs", "--ignore"} & set(call["argv"])
    assert call["argv"][3] == "--output"
    assert json.loads((program.parent / "perimeter.json").read_bytes()) == {"skipDirs": [], "ignore": ["gen"]}
    assert not Path(call["cwd"]).resolve().is_relative_to(project.resolve())
    assert "NODE_OPTIONS" not in call["env"] and "NODE_PATH" not in call["env"]
    assert "NODE_COMPILE_CACHE" in call["env"]  # Daodan's own caches are added after the caller's are dropped
    assert result["evidence"][0]["tech"] == "react"


def test_the_perimeter_reaches_the_fork_as_utf8_json_in_a_file_outside_the_project(started):
    project, program, _cli = started
    ignore = ("réact — \U0001F600", *(f"packages/service-{number}/generated/file-{number}.ts" for number in range(10000)))
    stack_analyser.run(project, skip_dirs=("node_modules", "dist"), ignore=ignore)
    [call] = fake_stack_analyser.calls(program)
    assert max(len(argument) for argument in call["argv"]) < 300
    path = Path(call["argv"][call["argv"].index("--perimeter") + 1])
    assert not path.resolve().is_relative_to(project.resolve())
    copy = (program.parent / "perimeter.json").read_bytes()
    assert "réact".encode("utf-8") in copy  # written as UTF-8, not as \u escapes
    assert json.loads(copy.decode("utf-8")) == {"skipDirs": ["node_modules", "dist"], "ignore": list(ignore)}


def test_the_catalogue_is_what_the_fork_writes(started):
    _project, program, cli = started
    assert stack_analyser.catalogue() == fake_stack_analyser.CATALOGUE
    [call] = fake_stack_analyser.calls(program)
    assert call["argv"][:3] == [stack_analyser.HEAP_OPTION, str(cli), "--catalogue"] and len(call["argv"]) == 4
    assert not {"--output", "--perimeter"} & set(call["argv"])


def test_a_cache_folder_that_cannot_be_used_is_a_gap(started, monkeypatch):
    project, program, _cli = started

    def unusable():
        raise OSError(13, "Permission denied")

    monkeypatch.setattr(engine_tools, "node_environment", unusable)
    for call in (lambda: stack_analyser.run(project), stack_analyser.catalogue):
        with pytest.raises(container.Gap) as gap:
            call()
        assert "Permission denied" in gap.value.cause and gap.value.remedy
    assert fake_stack_analyser.calls(program) == []

    def unusable_engines(_name):
        raise ValueError("DAODAN_SHARED_DIR must be an absolute path")

    monkeypatch.undo()  # the fixture's stand-ins go: `cli` is the real one
    monkeypatch.setattr(engine_tools, "shared_engine_dir", unusable_engines)
    stack_analyser.cli.cache_clear()
    with pytest.raises(container.Gap) as gap:
        stack_analyser.cli()
    assert "must be an absolute path" in gap.value.cause and gap.value.remedy


def test_perimeter_that_is_not_valid_unicode_is_a_gap_and_nothing_starts(started):
    """A lone surrogate comes from a directory name that is not UTF-8 on POSIX."""
    project, program, _cli = started
    with pytest.raises(container.Gap) as gap:
        stack_analyser.run(project, ignore=("\ud800",))
    assert "perimeter could not be written" in gap.value.cause and "not valid Unicode" in gap.value.cause
    assert gap.value.remedy and fake_stack_analyser.calls(program) == []


def test_perimeter_that_cannot_be_written_is_a_gap_and_nothing_starts(started, monkeypatch):
    project, program, _cli = started

    def full(_path, _data):
        raise OSError(28, "No space left on device")

    monkeypatch.setattr(Path, "write_bytes", full)
    with pytest.raises(container.Gap) as gap:
        stack_analyser.run(project)
    assert "perimeter could not be written" in gap.value.cause and "No space left" in gap.value.cause
    assert gap.value.remedy and fake_stack_analyser.calls(program) == []


def test_nothing_is_left_in_the_temporary_folder(started, monkeypatch):
    project, program, _cli = started
    stack_analyser.run(project)
    monkeypatch.setenv("FAKE_STACK_ANALYSER", "fail")
    with pytest.raises(container.Gap):
        stack_analyser.run(project)
    folders = [Path(call["cwd"]) for call in fake_stack_analyser.calls(program)]
    assert len(folders) == 2 and not any(folder.exists() for folder in folders)


def test_a_temporary_folder_under_another_name_gives_the_same_answer(started, tmp_path, monkeypatch):
    """Windows writes TEMP with the short name of a long or spaced user (`C:\\Users\\RUNNER~1`), and TMPDIR may go through
    a link: the answer is read at the folder's own name, as `confinement.read_source` asks."""
    project, _program, _cli = started
    folder = tmp_path / "a long temporary folder"
    folder.mkdir()
    if os.name == "nt":
        short = ctypes.create_unicode_buffer(32768)
        assert ctypes.windll.kernel32.GetShortPathNameW(str(folder), short, len(short))
        named = short.value
    else:
        named = str(tmp_path / "link")
        os.symlink(folder, named)
    monkeypatch.setattr(tempfile, "tempdir", named)
    assert stack_analyser.run(project)["evidence"][0]["tech"] == "react"
    assert not list(folder.iterdir())


def test_failed_cleanup_is_visible_in_the_gap(started, monkeypatch):
    project, _, _ = started
    clean = stack_analyser.tempfile.TemporaryDirectory.cleanup

    def failed(folder):
        clean(folder)
        raise PermissionError("locked")

    monkeypatch.setattr(stack_analyser.tempfile.TemporaryDirectory, "cleanup", failed)
    with pytest.raises(container.Gap, match="could not be removed") as gap:
        stack_analyser.run(project)
    assert "daodan-stack-" in gap.value.remedy


@pytest.mark.parametrize("mode, words", [("fail", ("exit 1", "heap limit")), ("garbage", ("not JSON",)),
                                         ("sleep", ("no answer", "2 s"))])
def test_a_run_that_fails_is_a_gap_with_its_cause(mode, words, started, monkeypatch):
    project, _program, _cli = started
    monkeypatch.setenv("FAKE_STACK_ANALYSER", mode)
    monkeypatch.setattr(stack_analyser, "TIMEOUT", 2)
    with pytest.raises(container.Gap) as gap:
        stack_analyser.run(project)
    assert all(word in gap.value.cause for word in words) and gap.value.remedy
    assert "the fake failed" not in gap.value.cause  # never echo project-controlled stderr


def test_output_budget_is_checked_before_json_decoding(started, monkeypatch):
    project, _, _ = started
    monkeypatch.setattr(stack_analyser, "MAX_OUTPUT_BYTES", 1)
    for call in (lambda: stack_analyser.run(project), stack_analyser.catalogue):
        with pytest.raises(container.Gap, match="exceeds 1 bytes"):
            call()


def test_over_budget_is_a_failed_checker_without_partial_package_facts(started, tmp_path, monkeypatch):
    from daodan.core import stack_recognition
    from test_codebase_map_stack_recognition import snapshot_of

    manifest = snapshot_of(tmp_path, {"package.json": '{"name":"demo"}'})
    monkeypatch.setattr(stack_analyser, "MAX_ITEMS", 1)
    record = stack_recognition.ensure(manifest)
    assert "stack-analyser" not in record["ran"] and record["tools"] is None
    assert record["ran"] == [] and "packages" not in record
    assert any(g["kind"] == "checker_failed" and "exceeds" in g["detail"] for g in record["gaps"])


def test_item_budget_includes_every_nested_component_before_normalization(monkeypatch):
    answer = {"evidence": [{}], "hostGaps": [{}], "childs": [{"declarations": [{}]},
              {"childs": [{"mentions": [{}, {}], "declarations": [{}]}]}]}
    monkeypatch.setattr(stack_analyser, "MAX_ITEMS", 10)
    stack_analyser._check_size(answer)
    with pytest.raises(container.Gap, match="exceeds 10 items"):
        stack_analyser._check_size({**answer, "hostHints": [{}]})
    monkeypatch.setattr(stack_analyser, "MAX_ITEMS", 9)
    with pytest.raises(container.Gap, match="exceeds 9 items"):
        stack_analyser._check_size(answer)
    with pytest.raises(container.Gap, match="exceeds 9 items"):
        stack_analyser.npm_aliases([(f"alias{i}", "npm:real@^1") for i in range(10)])


def test_the_lockfiles_have_one_budget_of_their_own_where_every_list_counts(monkeypatch):
    """Mercury stops at the same count and names the files it left out. An answer over it is one that Mercury did not bound."""
    cargo = {"path": "Cargo.lock", "packages": [["one", "1.0.0"], ["two", "1.0.0", "dev"]], "edges": [[0, 1]],
             "roots": [[0, "dev"]]}
    npm = {"path": "package-lock.json", "nodes": [{}, {}], "skipped": 1}
    pnpm = {"path": "pnpm-lock.yaml", "nodes": [{}], "edges": [{}], "roots": [{}], "skipped": 0}
    rules = [{"path": "package.json", "selector": [{}, {}]}] * 3
    answer = {"lockfiles": [cargo, None, {"packages": None}], "npmLocks": [npm], "nodeLocks": [pnpm], "nodeOverrides": rules}
    monkeypatch.setattr(stack_analyser, "MAX_LOCK_ROWS", 12)
    # Five files and the answer itself. Their rows are not among them, and no more are the rules that change them.
    monkeypatch.setattr(stack_analyser, "MAX_ITEMS", 7)
    stack_analyser._check_size(answer)
    for field, lock in (("lockfiles", {"markers": [""]}), ("npmLocks", {"nodes": [{}]}),
                        ("nodeLocks", {"nonRegistry": [""]}), ("nodeOverrides", {})):
        with pytest.raises(container.Gap, match="exceeds 12 lockfile rows"):
            stack_analyser._check_size({**answer, field: [*answer[field], lock]})
    with pytest.raises(container.Gap, match="exceeds 7 items"):
        stack_analyser._check_size({"lockfiles": [{"packages": []}] * 7})


def test_a_program_that_cannot_start_is_a_gap(started, monkeypatch):
    project, program, _cli = started
    monkeypatch.setattr(stack_analyser, "node", lambda _project: program.parent / "absent" / "node")
    with pytest.raises(container.Gap) as gap:
        stack_analyser.run(project)
    assert "could not start" in gap.value.cause and gap.value.remedy


# ------------------------------------------------------------------ the archive: check, unpack, publish

def _release(tmp_path: Path, program: str = "package/dist/cli.mjs") -> tuple[Path, str]:
    """A small archive with the same layout as the bundled recognizer, and its digest."""
    archive = tmp_path / "source" / "release.tgz"
    archive.parent.mkdir()
    with tarfile.open(archive, "w:gz") as bundle:
        body = b"console.log('stack-analyser');\n"
        member = tarfile.TarInfo(program)
        member.size = len(body)
        bundle.addfile(member, io.BytesIO(body))
    return archive, hashlib.sha256(archive.read_bytes()).hexdigest()


@pytest.fixture
def installed_under(tmp_path, monkeypatch):
    """The shared tool folder is `tmp_path`; `cli()` starts without an earlier call's answer and leaves none."""
    monkeypatch.setattr(engine_tools, "shared_engine_dir", lambda name: tmp_path / name)
    stack_analyser.cli.cache_clear()
    yield tmp_path / "stack-analyser"
    stack_analyser.cli.cache_clear()


def test_a_release_with_another_sha256_is_not_installed(tmp_path, monkeypatch, installed_under):
    archive, _digest = _release(tmp_path)
    monkeypatch.setattr(stack_analyser, "ARCHIVE", archive)
    monkeypatch.setattr(stack_analyser, "SHA256", "0" * 64)
    with pytest.raises(container.Gap) as gap:
        stack_analyser.cli()
    assert "checksum mismatch" in gap.value.cause and gap.value.remedy
    assert not any(installed_under.iterdir())  # not even a partial install


def test_an_install_that_failed_is_not_tried_again_in_the_same_process(tmp_path, monkeypatch, installed_under):
    attempts = []

    def refuse(*_args, **_kwargs):
        attempts.append(1)
        raise OSError("no route to host")

    monkeypatch.setattr(engine_tools, "publish", refuse)
    with pytest.raises(container.Gap) as first:
        stack_analyser.cli()
    with pytest.raises(container.Gap) as second:
        stack_analyser.cli()
    assert second.value is first.value and "no route to host" in first.value.cause and len(attempts) == 1
    assert "restart Daodan" in first.value.remedy  # one process stays up: analyzing again returns this same gap

    def unavailable(_project):
        attempts.append(2)
        raise runtime.Unavailable("no room", "free 1 GB")

    monkeypatch.setattr(runtime, "node", unavailable)
    for _ in range(2):
        with pytest.raises(container.Gap) as node_gap:
            stack_analyser.node(tmp_path)
    assert node_gap.value.cause == "no room" and attempts == [1, 2]


def test_a_remembered_failure_does_not_grow_its_traceback(tmp_path, monkeypatch, installed_under):
    def refuse(*_args, **_kwargs):
        raise OSError("no route to host")

    monkeypatch.setattr(engine_tools, "publish", refuse)
    lengths = []
    for _ in range(4):
        with pytest.raises(container.Gap) as gap:
            stack_analyser.cli()
        depth, trace = 0, gap.value.__traceback__
        while trace:
            depth, trace = depth + 1, trace.tb_next
        lengths.append(depth)
    assert len(set(lengths[1:])) == 1 and lengths[-1] <= lengths[1], lengths


def test_missing_archive_is_an_installation_gap_without_a_network_fallback(tmp_path, monkeypatch, installed_under):
    monkeypatch.setattr(stack_analyser, "ARCHIVE", tmp_path / "missing.tgz")
    monkeypatch.setattr(engine_tools, "download", lambda *a, **kw: pytest.fail("unexpected download"))
    with pytest.raises(container.Gap) as gap:
        stack_analyser.cli()
    assert "missing.tgz" in gap.value.cause and "reinstall Daodan" in gap.value.remedy
    assert not any(installed_under.iterdir())


def test_the_bundled_cli_installs_offline_and_is_reused(monkeypatch, installed_under):
    monkeypatch.setattr(engine_tools, "download", lambda *a, **kw: pytest.fail("unexpected download"))
    first = stack_analyser.cli()
    home, = installed_under.iterdir()
    assert first == home / "package" / "dist" / "cli.mjs" and first.is_file()
    package = json.loads((home / "package/package.json").read_text(encoding="utf-8"))
    assert package["version"] == stack_analyser.VERSION
    assert (home / "package/LICENSE").is_file()
    assert not (home / "release.tgz").exists()
    stack_analyser.cli.cache_clear()  # a new process: only the folder remembers the install
    monkeypatch.setattr(engine_tools, "unpack", lambda *a: pytest.fail("unexpected second extraction"))
    assert stack_analyser.cli() == first


def test_a_release_without_the_program_is_a_gap(tmp_path, monkeypatch, installed_under):
    archive, digest = _release(tmp_path, program="package/README.md")
    monkeypatch.setattr(stack_analyser, "ARCHIVE", archive)
    monkeypatch.setattr(stack_analyser, "SHA256", digest)
    with pytest.raises(container.Gap) as gap:
        stack_analyser.cli()
    assert "package/dist/cli.mjs" in gap.value.cause and not any(installed_under.iterdir())


# ------------------------------------------------------------------ Node

def test_node_is_the_executable_of_daodan_s_own_node(tmp_path, monkeypatch):
    seen = []
    monkeypatch.setattr(runtime, "node", lambda project: seen.append(project) or tmp_path / "node-v1")
    assert stack_analyser.node(tmp_path) == tmp_path / "node-v1" / engine_tools.executable_name("node")
    assert seen == [tmp_path]


def test_a_shared_folder_that_is_not_absolute_is_a_node_gap(tmp_path, monkeypatch):
    monkeypatch.setenv("DAODAN_SHARED_DIR", "relative/folder")
    with pytest.raises(container.Gap) as gap:
        stack_analyser.node(tmp_path)
    assert "absolute path" in gap.value.cause and gap.value.remedy


def test_a_cut_off_node_download_is_unavailable():
    with pytest.raises(runtime.Unavailable) as error:
        with runtime.fetching("Node", "nodejs.org"):
            raise http.client.IncompleteRead(b"")
    assert "could not be downloaded" in error.value.reason and "nodejs.org" in error.value.install


def test_a_temporary_folder_that_cannot_be_made_is_a_gap(started, monkeypatch):
    project, program, _cli = started

    def full(*_args, **_kwargs):
        raise OSError(28, "No space left on device")

    monkeypatch.setattr(stack_analyser.tempfile, "TemporaryDirectory", full)
    for call in (lambda: stack_analyser.run(project), stack_analyser.catalogue):
        with pytest.raises(container.Gap) as gap:
            call()
        assert "No space left" in gap.value.cause and gap.value.remedy
    assert fake_stack_analyser.calls(program) == []


def test_a_node_that_cannot_be_installed_is_a_gap(tmp_path, monkeypatch):
    def unavailable(_project):
        raise runtime.Unavailable("no room", "free 1 GB")

    monkeypatch.setattr(runtime, "node", unavailable)
    with pytest.raises(container.Gap) as gap:
        stack_analyser.node(tmp_path)
    assert gap.value.cause == "no room" and gap.value.remedy.startswith("free 1 GB; ")
    assert "restart Daodan" in gap.value.remedy


def test_a_first_install_writes_nothing_on_stdout(tmp_path, monkeypatch, installed_under, capfd):
    """The stdio MCP server and `snapshot.py hook` reach `run` (`technologies.ensure`): their stdout is a protocol
    stream, so the release's and Node's lines of a first install go to stderr."""
    archive, digest = _release(tmp_path)
    monkeypatch.setattr(stack_analyser, "ARCHIVE", archive)
    monkeypatch.setattr(stack_analyser, "SHA256", digest)
    program = fake_stack_analyser.install(tmp_path / "tool")

    def first_node(_project):  # what `runtime.Tool._install` prints on a first use
        print("installing node (first use)", flush=True)
        return program.parent

    monkeypatch.setattr(runtime, "node", first_node)
    monkeypatch.setattr(engine_tools, "executable_name", lambda _name: program.name)  # `node.bat` on Windows
    project = tmp_path / "project"
    project.mkdir()
    stack_analyser.run(project)
    stack_analyser.cli.cache_clear()
    for item in installed_under.iterdir():  # another machine: the release is installed again
        shutil.rmtree(item)
    stack_analyser.catalogue()
    out, err = capfd.readouterr()
    assert out == "" and err.count("installing Mercury") == 2 and err.count("installing node") == 2


def test_node_is_not_installed_when_the_release_cannot_be_had(started, monkeypatch):
    project, _program, _cli = started
    asked = []
    monkeypatch.setattr(stack_analyser, "node", lambda project: asked.append(project))

    def absent():
        raise container.Gap("no release", "connect")

    monkeypatch.setattr(stack_analyser, "cli", absent)
    for call in (lambda: stack_analyser.run(project), stack_analyser.catalogue):
        with pytest.raises(container.Gap):
            call()
    assert asked == []
