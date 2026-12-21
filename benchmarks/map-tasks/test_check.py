"""The judge on the reference solutions, on empty answers and on wrong ones, and the references against Jedi.

    uv run --no-project --with pytest --with jedi==0.20.2 python -m pytest benchmarks/map-tasks -q

`MAP_TASKS_PROJECT` names a clean checkout of the pinned commit; without it git fetches one. The project is only read:
its code never runs here. Jedi answers without executing it, on a search path that holds the project alone.
"""
from __future__ import annotations

import ast
import difflib
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "tests")]
import check  # noqa: E402
from real_build_tools import checkout_source  # noqa: E402

TASKS = json.loads((HERE / "tasks.json").read_text(encoding="utf-8"))
REFERENCE = check.PATCH.read_bytes()
SERVICE, TASK, VIEW = "bookmarks/services/bookmarks.py", "bookmarks/services/tasks.py", "bookmarks/views/bookmarks.py"


def git(project: Path, *words: str) -> str:
    return subprocess.run(["git", *words], cwd=project, check=True, capture_output=True, text=True).stdout


@pytest.fixture(scope="module")
def project(tmp_path_factory) -> Path:
    if given := os.environ.get("MAP_TASKS_PROJECT"):
        assert git(Path(given), "rev-parse", "HEAD").strip() == TASKS["commit"], "another commit is checked out"
        assert not git(Path(given), "status", "--porcelain"), "the checkout has changes"
        return Path(given).resolve()
    folder = tmp_path_factory.mktemp("map-tasks") / "project"
    checkout_source(folder, TASKS)
    return folder


def answer(names) -> bytes:
    return json.dumps({"functions": list(names)}).encode()


@pytest.mark.parametrize("task", ["callers", "impact"])
def test_only_the_exact_functions_solve_a_search(task):
    right = sorted(check.REFERENCE[task])
    assert check.functions(task, answer(reversed(right))) == {"solved": True, "missing": [], "extra": []}
    assert check.functions(task, answer(right[1:])) == {"solved": False, "missing": right[:1], "extra": []}
    assert check.functions(task, answer([*right, "manage.py::main"])) == {
        "solved": False, "missing": [], "extra": ["manage.py::main"]}
    without_class = [name.split("::")[0] + "::" + name.split(".")[-1] for name in right]
    assert not check.functions(task, answer(without_class))["solved"]
    assert check.functions(task, answer([]))["missing"] == right


@pytest.mark.parametrize("given", [b"", b"feeds.py", b"[]", b"{}", b'{"functions": "all"}', b'{"functions": [1]}',
                                   b"\xff"])
def test_an_answer_that_cannot_be_read_is_not_solved_and_says_why(given):
    verdict = check.functions("callers", given)
    assert not verdict["solved"] and verdict["cause"]


def test_the_direct_callers_alone_do_not_solve_the_impact():
    verdict = check.functions("impact", answer(["bookmarks/api/routes.py::BookmarkViewSet.check",
                                                "bookmarks/services/bookmarks.py::_update_bookmark_tags"]))
    assert not verdict["solved"] and len(verdict["missing"]) == 8


def changed(project: Path, path: str, old: str, new: str, *, after: str = "") -> bytes:
    """A patch of `path` that turns `old`, found once, into `new`; `after` is the text the file holds by then."""
    before = after or (project / path).read_text(encoding="utf-8")
    assert before.count(old) == 1
    return "".join(difflib.unified_diff(before.splitlines(keepends=True), before.replace(old, new).splitlines(
        keepends=True), f"a/{path}", f"b/{path}")).encode()


def renamed(project: Path, path: str, old: str, new: str) -> str:
    text = (project / path).read_text(encoding="utf-8")
    assert text.count(old) == 1
    return text.replace(old, new)


def test_the_reference_edit_solves_the_edit_whatever_its_layout_and_comments(project):
    assert check.edit(REFERENCE, project) == {"solved": True, "differs": []}
    call = "        tasks.create_html_snapshot(bookmark)\n"
    laid_out = changed(project, SERVICE, call, "        # queued\n        tasks.queue_html_snapshot(\n"
                       "            bookmark\n        )\n")
    others = b"diff --git" + b"diff --git".join(
        part for part in REFERENCE.split(b"diff --git")[1:] if SERVICE.encode() not in part)
    assert check.edit(others + laid_out, project) == {"solved": True, "differs": []}
    assert check.edit(others, project) == {"solved": False, "differs": [SERVICE]}


def test_a_wrong_edit_is_not_solved_and_names_the_files(project):
    view = renamed(project, VIEW, "    tasks.create_html_snapshot(bookmark)", "    tasks.queue_html_snapshot(bookmark)")
    task = renamed(project, TASK, "def create_html_snapshot(", "def queue_html_snapshot(")
    wrong = {  # each one is the whole reference and one change more
        "the view of the same name": (VIEW, changed(
            project, VIEW, "def create_html_snapshot(", "def queue_html_snapshot(", after=view)),
        "the form field of the same name": (VIEW, changed(
            project, VIEW, 'if "create_html_snapshot" in', 'if "queue_html_snapshot" in', after=view)),
        "an alias for the old name": (TASK, changed(
            project, TASK, "def create_html_snapshots(", "create_html_snapshot = queue_html_snapshot\n\n\n"
            "def create_html_snapshots(", after=task)),
        "a file that is not Python any more": (TASK, changed(
            project, TASK, "def create_html_snapshots(", "def (", after=task)),
        "a template": ("bookmarks/templates/bookmarks/details/assets.html", changed(
            project, "bookmarks/templates/bookmarks/details/assets.html", 'name="create_html_snapshot"',
            'name="queue_html_snapshot"')),
        "a new file": ("answer.json", b"--- /dev/null\n+++ b/answer.json\n@@ -0,0 +1 @@\n+{}\n"),
    }
    for what, (path, more) in wrong.items():
        assert check.edit(REFERENCE + more, project) == {"solved": False, "differs": [path]}, what


@pytest.mark.parametrize("given", [b"", b"done", REFERENCE + REFERENCE])
def test_an_edit_that_does_not_apply_is_not_solved_and_says_why(project, given):
    verdict = check.edit(given, project)
    assert not verdict["solved"] and verdict["cause"]


def test_the_judge_leaves_the_clone_as_it_was(project, tmp_path):
    clone = tmp_path / "clone"  # its own: the other tests have already judged this edit on `project`
    git(tmp_path, "clone", "-q", "--no-hardlinks", str(project), str(clone))
    before = git(clone, "count-objects", "-v"), git(clone, "status", "--porcelain")
    assert check.edit(REFERENCE, clone)["solved"]
    assert (git(clone, "count-objects", "-v"), git(clone, "status", "--porcelain")) == before


@pytest.fixture(scope="module")
def script(project):
    """Jedi, in this interpreter and never in an environment the project brings, on the project's own files."""
    jedi = pytest.importorskip("jedi")
    held = jedi.Project(project, sys_path=[], smart_sys_path=False, added_sys_path=[str(project)])
    return lambda path: jedi.Script(path=project / path, project=held, environment=jedi.InterpreterEnvironment())


def holder(source: str, line: int) -> tuple[str, int, int]:
    """The innermost function around a line: its name with its class, and where the name stands."""
    found = ("", 0, 0)

    def visit(node: ast.AST, names: tuple[str, ...]) -> None:
        nonlocal found
        for child in ast.iter_child_nodes(node):
            named = isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
            inner = (*names, child.name) if named else names
            if named and not isinstance(child, ast.ClassDef) and child.lineno <= line <= child.end_lineno:
                text = source.splitlines()[child.lineno - 1]
                found = ".".join(inner), child.lineno, text.index(child.name, text.index("def ") + 4)
            visit(child, inner)

    visit(ast.parse(source), ())
    return found


def calls(source: str) -> set[tuple[int, int]]:
    """Where the name of each called function or method ends."""
    return {(node.func.end_lineno, node.func.end_col_offset) for node in ast.walk(ast.parse(source))
            if isinstance(node, ast.Call)}


@pytest.mark.parametrize("task, path, name, further", [
    ("callers", "bookmarks/queries.py", "query_shared_bookmarks", False),
    ("impact", "bookmarks/services/auto_tagging.py", "get_tags", True),
])
def test_jedi_finds_the_callers_the_reference_names(project, script, task, path, name, further):
    lines = (project / path).read_text(encoding="utf-8").splitlines()
    start = next(number for number, text in enumerate(lines, 1) if text.startswith(f"def {name}("))
    found: dict[str, set[int]] = {}
    todo = [(path, name, start, 4)]
    while todo:
        path, name, line, column = todo.pop()
        for one in script(path).get_references(line, column, scope="project"):
            where = one.module_path.relative_to(project).as_posix()
            if not where.startswith("bookmarks/") or where.startswith(("bookmarks/tests/", "bookmarks/tests_e2e/")):
                continue
            source = one.module_path.read_text(encoding="utf-8")
            if (one.line, one.column + len(name)) not in calls(source):
                continue
            caller, at, stands = holder(source, one.line)
            label = f"{where}::{caller}"
            if further and label not in found:
                todo.append((where, caller.split(".")[-1], at, stands))
            found.setdefault(label, set()).add(one.line)
    assert {label: sorted(at) for label, at in found.items()} == check.REFERENCE[task]


def test_jedi_renames_what_the_reference_renames_but_the_strings(project, script):
    lines = (project / TASK).read_text(encoding="utf-8").splitlines()
    start = next(number for number, text in enumerate(lines, 1) if text.startswith("def create_html_snapshot("))
    diff = script(TASK).rename(start, 4, new_name="queue_html_snapshot").get_diff()

    def added(patch: str) -> list[str]:
        return sorted(line for line in patch.splitlines() if line.startswith("+") and not line.startswith("+++"))

    strings = [line for line in added(REFERENCE.decode()) if 'patch.object(tasks, "queue_html_snapshot")' in line]
    assert len(strings) == 4
    assert sorted(added(diff) + strings) == added(REFERENCE.decode())
