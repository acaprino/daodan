"""Judge one answer of a map task (README) without a person and without running the project.

    python benchmarks/map-tasks/check.py callers|impact ANSWER.json
    python benchmarks/map-tasks/check.py edit ANSWER.patch --project CLONE

ANSWER is the `answer.json` the agent wrote or, for `edit`, the diff of its copy from the pinned commit. CLONE is any
clone that holds that commit: git applies both patches to an index and an object store of their own, so nothing is
checked out and the clone is not changed. Prints the verdict and exits 0 only for a solved task. An answer that
cannot be read or applied is not solved, with its cause.
"""
from __future__ import annotations

import argparse
import ast
import json
import os
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
COMMIT = json.loads((HERE / "tasks.json").read_text(encoding="utf-8"))["commit"]
REFERENCE = json.loads((HERE / "reference.json").read_text(encoding="utf-8"))
PATCH = HERE / "edit.patch"


def functions(task: str, answer: bytes) -> dict:
    """Solved when the answer names exactly the functions of the reference."""
    try:
        given = json.loads(answer)["functions"]
    except (ValueError, KeyError, TypeError) as error:
        return {"solved": False, "cause": f"no list of functions: {type(error).__name__}"}
    if not isinstance(given, list) or not all(isinstance(name, str) for name in given):
        return {"solved": False, "cause": "no list of functions: not a list of strings"}
    expected, found = set(REFERENCE[task]), set(given)
    return {"solved": found == expected, "missing": sorted(expected - found), "extra": sorted(found - expected)}


def program(source: bytes) -> str:
    """The syntax tree, which holds neither layout nor comments."""
    return ast.dump(ast.parse(source))


def edit(answer: bytes, project: Path) -> dict:
    """Solved when the answer leaves the same project as the reference patch: every Python file with the same syntax
    tree, so the same program, and every other file with the same bytes."""
    with tempfile.TemporaryDirectory() as folder:
        objects = subprocess.run(["git", "rev-parse", "--path-format=absolute", "--git-path", "objects"], cwd=project,
                                 check=True, capture_output=True, text=True).stdout.strip()
        environment = {**os.environ, "GIT_OBJECT_DIRECTORY": folder, "GIT_INDEX_FILE": str(Path(folder, "index")),
                       "GIT_ALTERNATE_OBJECT_DIRECTORIES": objects}

        def git(*words: str, given: bytes = b"") -> bytes:
            return subprocess.run(["git", *words], cwd=project, env=environment, input=given, check=True,
                                  capture_output=True).stdout

        def patched(patch: bytes) -> str:
            git("read-tree", COMMIT)
            git("apply", "--cached", "--whitespace=nowarn", given=patch)
            return git("write-tree").decode().strip()

        def same(path: str) -> bool:
            if not path.endswith(".py"):
                return False
            try:
                return program(git("show", f"{expected}:{path}")) == program(git("show", f"{found}:{path}"))
            except (subprocess.CalledProcessError, SyntaxError, ValueError):  # not in both trees, or not Python
                return False

        expected = patched(PATCH.read_bytes())
        try:
            found = patched(answer)
        except subprocess.CalledProcessError as error:
            return {"solved": False, "cause": error.stderr.decode(errors="replace").strip()}
        changed = git("diff-tree", "-r", "-z", "--name-only", "--no-renames", expected, found).decode().split("\0")
        differs = [path for path in changed if path and not same(path)]
        return {"solved": not differs, "differs": differs}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("task", choices=("callers", "impact", "edit"))
    parser.add_argument("answer", type=Path)
    parser.add_argument("--project", type=Path, help="a clone that holds the pinned commit, for `edit`")
    args = parser.parse_args()
    if args.task == "edit" and args.project is None:
        parser.error("`edit` needs --project")
    answer = args.answer.read_bytes() if args.answer.exists() else b""
    verdict = edit(answer, args.project) if args.task == "edit" else functions(args.task, answer)
    print(json.dumps({"task": args.task, **verdict}, indent=2))
    raise SystemExit(0 if verdict["solved"] else 1)


if __name__ == "__main__":
    main()
