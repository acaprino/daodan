"""The change sets of the App: two commits of a repository compared by Git, with their secrets masked.

    python -B -m pytest -q -p no:cacheprovider tests/test_commit_changes.py

No network: the repository is a local one Git serves from a folder.
"""
from __future__ import annotations

import os
import subprocess
from pathlib import Path

import pytest

from daodan.core import app as launcher
from daodan.core import commit_changes, repository
from daodan.core.container import Gap

CLEAN = {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1", "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
         "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}
KEY = "-----BEGIN RSA PRIVATE KEY-----\n" + "\n".join(["MIIEpAIBAAKCAQEA" + "q7Zx" * 12] * 6) + "\n-----END RSA PRIVATE KEY-----\n"


def git(folder: Path, *arguments: str) -> str:
    return subprocess.run(["git", *arguments], cwd=folder, env={**os.environ, **CLEAN}, check=True,
                          capture_output=True, text=True).stdout.strip()


def commit(folder: Path, name: str) -> str:
    git(folder, "add", "-A")
    git(folder, "commit", "-q", "-m", name)
    return git(folder, "rev-parse", "HEAD")


@pytest.fixture
def shop(tmp_path):
    """Three commits of a repository, with the checkout of any of them as the app makes it."""
    folder = tmp_path / "origin"
    folder.mkdir()
    git(folder, "init", "-q", "-b", "main")
    (folder / "cart.py").write_text("".join(f"line_{n} = {n}\n" for n in range(40)), encoding="utf-8")
    (folder / "old name.py").write_text("".join(f"kept_{n} = {n}\n" for n in range(20)), encoding="utf-8")
    (folder / "gone.py").write_text("gone = 1\n", encoding="utf-8")
    (folder / "logo.bin").write_bytes(b"\0\1\2")
    work = tmp_path / "work"

    def checked() -> Path:
        return repository._clone(folder.as_uri(), "main", work / "repositories/o/n", work, transports=("file",))[0]

    first = commit(folder, "one")
    checkouts = [checked()]
    (folder / "cart.py").write_text("".join(f"line_{n} = {n if n != 20 else 'total'}\n" for n in range(40)), encoding="utf-8")
    second = commit(folder, "two")
    (folder / "gone.py").unlink()
    git(folder, "mv", "old name.py", "nome è.py")
    (folder / "new.py").write_bytes(b"a = 1\rdiff --git a/x b/x\nb = 2\n")  # a lone carriage return is not a line's end
    (folder / "logo.bin").write_bytes(b"\0\1\3")
    third = commit(folder, "three")
    checkouts.append(checked())
    return {"folder": folder, "work": work, "commits": [first, second, third], "checkouts": checkouts, "checked": checked}


def compared(shop, checkout: Path, base: str | None = None) -> dict:
    return commit_changes.changes(checkout, shop["work"], base, transports=("file",))


def test_a_commit_is_compared_with_its_parent_which_the_shallow_checkout_does_not_hold(shop):
    found = compared(shop, shop["checkouts"][1])
    first, second, third = shop["commits"]
    assert (found["commit"], found["base"], found["cause"]) == (third, second, None)
    assert [(item["commit"], item["kind"]) for item in found["bases"]] == [(second, "parent"), (first, "analysed")]
    files = {item["path"]: item for item in found["files"]}
    assert {path: item["status"] for path, item in files.items()} == {
        "gone.py": "deleted", "logo.bin": "modified", "new.py": "added", "nome è.py": "renamed"}
    assert files["nome è.py"]["old_path"] == "old name.py" and files["nome è.py"]["patch"] == ""
    assert files["logo.bin"]["patch"] == ""  # a binary has no lines to show
    assert files["new.py"]["patch"] == "@@ -0,0 +1,2 @@\n+a = 1\rdiff --git a/x b/x\n+b = 2"
    assert files["gone.py"]["patch"] == "@@ -1 +0,0 @@\n-gone = 1"
    assert git(shop["checkouts"][1], "status", "--porcelain") == ""  # the checkout's files are as they were


def test_a_commit_analysed_before_is_compared_without_the_network(shop):
    git(shop["folder"], "tag", "keep")
    shop["folder"].rename(shop["folder"].with_name("unreachable"))
    found = compared(shop, shop["checkouts"][1], shop["commits"][0])
    cart = next(item for item in found["files"] if item["path"] == "cart.py")
    assert found["cause"] is None and "-line_20 = 20\n+line_20 = total" in cart["patch"]
    assert cart["patch"].startswith("@@ -18,7 +18,7 @@\n")  # the numbers alone: the heading quotes the file
    parent = compared(shop, shop["checkouts"][1])  # the parent has to be fetched: the cause is said, the choice stays
    assert parent["cause"] and parent["files"] == [] and len(parent["bases"]) == 2


def test_a_first_commit_has_nothing_before_it_and_no_other_name_reaches_git(shop, tmp_path):
    first = compared(shop, shop["checkouts"][0])
    assert [item["kind"] for item in first["bases"]] == ["analysed"]
    alone = repository._clone(shop["folder"].as_uri(), "main", tmp_path / "alone", shop["work"], transports=("file",))[0]
    assert [item["kind"] for item in compared(shop, alone)["bases"]] == ["parent"]
    for refused in ("--output=x", "HEAD", "f" * 40):
        with pytest.raises(ValueError, match="not one the app offers"):
            compared(shop, shop["checkouts"][1], refused)


def test_a_repository_with_one_commit_has_no_comparison(tmp_path):
    folder = tmp_path / "origin"
    folder.mkdir()
    git(folder, "init", "-q", "-b", "main")
    (folder / "a.py").write_text("a = 1\n", encoding="utf-8")
    commit(folder, "one")
    alone = repository._clone(folder.as_uri(), "main", tmp_path / "n", tmp_path / "work", transports=("file",))[0]
    found = commit_changes.changes(alone, tmp_path / "work", transports=("file",))
    assert (found["base"], found["bases"], found["files"], found["cause"]) == (None, [], [], None)


def test_a_secret_of_several_lines_leaves_masked_and_a_patch_not_checked_does_not_leave(shop, monkeypatch):
    (shop["folder"] / "key.pem").write_text(KEY, encoding="utf-8")
    commit(shop["folder"], "four")
    patch = next(item for item in compared(shop, shop["checked"]())["files"] if item["path"] == "key.pem")["patch"]
    assert "MIIEpAIBAAKCAQEA" not in patch and "***" in patch and patch.count("\n+") == KEY.count("\n")

    def unavailable(text, name):
        raise Gap("no rules", "build them")
    monkeypatch.setattr(commit_changes.secret_mask, "masked", unavailable)
    item = next(item for item in compared(shop, shop["checked"]())["files"] if item["path"] == "key.pem")
    assert item["patch"] == "" and item["omitted"] == "secrets"


def test_a_patch_over_the_limit_is_left_out_and_said(shop, monkeypatch):
    monkeypatch.setattr(commit_changes, "MAX_PATCH", 30)
    files = {item["path"]: item for item in compared(shop, shop["checkouts"][1])["files"]}
    assert files["new.py"]["omitted"] == "size" and files["new.py"]["patch"] == "" and files["gone.py"]["patch"]
    monkeypatch.setattr(commit_changes, "MAX_FILES", 1)
    found = compared(shop, shop["checkouts"][1])
    assert len(found["files"]) == 1 and found["total"] == 4


def test_the_app_answers_for_the_selected_commit_alone(tmp_path, monkeypatch):
    app = launcher.App(tmp_path / "work", environment={})
    with pytest.raises(ValueError, match="no repository"):
        app.changes({})
    app.context = {"path": str(tmp_path), "run_id": "file-0"}
    with pytest.raises(ValueError, match="opened project file"):
        app.changes({})
    app.service = object()
    monkeypatch.setattr(commit_changes, "changes", lambda path, work, base: {"asked": [path, base]})
    assert app.changes({"base": "a" * 40}) == {"asked": [str(tmp_path), "a" * 40]}
