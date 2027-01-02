"""Git on the host runs no program that the analyzed project's repository names (AGENTS.md).

    PATH=/usr/bin:/bin python -B -m pytest -q -p no:cacheprovider tests/test_codebase_map_host_git.py

The project is a partial clone with a sparse index: a command that needs an object its store does not hold fetches it,
and each promisor remote names a program of the project for its transport, and the fetch itself one for the password of a
certificate. The control asks the same questions without Daodan's options and environment: a `git` that cleans the configuration first leaves no mark and proves nothing.
"""
from __future__ import annotations

import contextlib
import os
import shutil
import subprocess
from pathlib import Path

import pytest

from daodan.core import commit_changes, container, repository, review_experience, run_store, source_files, tree_scope

CLEAN = {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1", "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
         "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}
GUARDS = ("GIT_NO_LAZY_FETCH", "GIT_ALLOW_PROTOCOL", "GIT_OPTIONAL_LOCKS")
QUESTIONS = {"check-ignore", "rev-parse", "ls-files", "check-attr", "grep", "config", "status",  # about the project
             "show", "cat-file", "fetch", "diff"}  # about the app's own checkout
TRANSPORTS = ("ssh", "uploadpack", "ext", "gitproxy", "nameless")


def git(folder: Path, *arguments: str) -> str:
    return subprocess.run(["git", *arguments], cwd=folder, env={**os.environ, **CLEAN}, check=True,
                          capture_output=True, text=True).stdout.strip()


@pytest.fixture
def hostile(tmp_path):
    """`(the project, the app's work folder, where the project's programs leave their marks)`. The project stands where
    the app keeps a checkout, in a folder its commit names, beside an earlier commit's: one store answers both."""
    marks, new = tmp_path / "marks", tmp_path / "work/repositories/shop/new/source"
    marks.mkdir()
    for path, text in {"src/app.py": "import django\n", "build/pack.py": "x = 1\n", "hidden/x.py": "x = 1\n",
                       ".gitignore": "out/\n", "out/x.log": "x\n"}.items():
        (new / path).parent.mkdir(parents=True, exist_ok=True)
        (new / path).write_text(text, encoding="utf-8")
    try:
        git(new, "init", "-q")
        for message in ("one", "two", "three"):
            (new / "src/app.py").write_text(f"import django  # {message}\n", encoding="utf-8")
            git(new, "add", "-A")
            git(new, "commit", "-q", "-m", message)
        *earlier, commit = git(new, "rev-list", "--reverse", "HEAD").split()
        missing = [git(new, "rev-parse", "HEAD:hidden"), *earlier]
        git(new, "sparse-checkout", "init", "--cone", "--sparse-index")
        git(new, "sparse-checkout", "set", "src", "build")
    except (OSError, subprocess.CalledProcessError) as error:
        pytest.skip(f"this machine's Git makes no sparse index: {error}")
    project = new.parent.with_name(commit) / repository.CHECKOUT
    new.parent.rename(project.parent)

    def program(name: str) -> str:
        path = project / "tools" / name
        path.parent.mkdir(exist_ok=True)
        path.write_text(f"#!/bin/sh\ntouch '{marks.as_posix()}/{name}'\nexit 1\n", encoding="utf-8")
        path.chmod(0o755)
        return path.as_posix()

    for name, value in {
            "core.fsmonitor": program("fsmonitor"),
            "remote.ssh.url": "ssh://git@shop.invalid/shop.git", "core.sshCommand": program("ssh"),
            "protocol.ssh.allow": "always",  # the project's word for a transport goes before `-c protocol.allow=never`
            "remote.uploadpack.url": project.as_posix(), "remote.uploadpack.uploadpack": program("uploadpack"),
            "remote.ext.url": "ext::" + program("ext"), "protocol.ext.allow": "always",
            "remote.gitproxy.url": "git://shop.invalid/shop.git", "core.gitProxy": program("gitproxy"),
            "remote.nameless.url": "::x", "alias.remote-": "!" + program("nameless"),  # Git asks `git remote-` for it
            # read before any transport is checked, and the password is asked before the network
            "fetch.bundleURI": "https://shop.invalid/shop.bundle", "http.sslCert": (new / "cert.pem").as_posix(),
            "http.sslCertPasswordProtected": "true", "credential.helper": "!" + program("bundle"),
            "remote.origin.url": "ssh://git@shop.invalid/shop.git"}.items():
        git(project, "config", "--local", name, value)
    for name in TRANSPORTS:
        git(project, "config", "--local", f"remote.{name}.promisor", "true")
    for name in missing:
        stored = project / ".git/objects" / name[:2] / name[2:]
        stored.chmod(0o644)  # Windows deletes no read-only file
        stored.unlink()
    shutil.copytree(project / ".git", project.parent.with_name(earlier[0]) / repository.CHECKOUT / ".git")
    return project, tmp_path / "work", marks


def ask(project: Path, work: Path) -> None:
    """Every question Daodan asks Git about a project, and about a checkout of the app's."""
    perimeter = tree_scope.Perimeter(project)
    files = [path.relative_to(project).as_posix() for path in source_files.iter_walked(project, perimeter)]
    source_files.git_attributes(project, [*files, ".gitattributes"], ("linguist-vendored",))
    source_files.git_binary(project, files)
    source_files.git_tracked(project)
    source_files.git_info(project)
    review_experience.checkout_home(project)
    # a store that does not answer is refused, or a gap
    with contextlib.suppress(run_store.RunControlError):
        run_store.tracked(project / ".daodan")
    with contextlib.suppress(container.Gap):
        container.tracked(project)
    commit_changes.changes(project, work)
    for earlier in project.parent.parent.iterdir():
        with contextlib.suppress(ValueError):
            commit_changes._compared(project, earlier.name, work, repository.ALLOWED)


def command(argv: list[str]) -> str:
    """The command of one line of Git, past the options that stand before it."""
    words = iter(argv[1:])
    for word in words:
        if word in ("-c", "-C"):
            next(words)
        elif not word.startswith("-"):
            return word
    return ""


@pytest.mark.parametrize("older", [False, True], ids=["this Git", "a Git without GIT_NO_LAZY_FETCH"])
def test_no_question_to_git_runs_a_program_the_repository_names(hostile, monkeypatch, older):
    """A Git older than the releases that read GIT_NO_LAZY_FETCH still starts a fetch: it ends before it reads an address,
    and GIT_ALLOW_PROTOCOL refuses every transport, whatever `protocol.<name>.allow` the project sets."""
    project, work, marks = hostile
    real, asked = subprocess.run, []

    def run(argv, **options):
        if older:
            options["env"] = {**options["env"], "LC_ALL": "C"}
            del options["env"]["GIT_NO_LAZY_FETCH"]
        done = real(argv, **options)
        asked.append((argv, options, done.returncode))
        if command(argv) != "fetch":  # the one Daodan asks for names its transports
            assert "not allowed" not in str(done.stderr), "Git's own fetch went as far as its transport"
        return done

    monkeypatch.setattr(subprocess, "run", run)
    ask(project, work)
    monkeypatch.undo()
    assert sorted(path.name for path in marks.iterdir()) == []
    # Such a Git can also die while it writes to the fetch that was refused: Daodan then asks no further.
    assert {command(argv) for argv, *_ in asked} == QUESTIONS or any(code < 0 for *_, code in asked)
    # Before Git 2.29 the name of the transport is all that stands between the project and its program.
    allowed = {options["env"]["GIT_ALLOW_PROTOCOL"] for argv, options, _ in asked if command(argv) != "fetch"}
    assert "" not in allowed and len(allowed) > 1

    for argv, options, _ in asked:
        plain = {name: value for name, value in (options.get("env") or os.environ).items() if name not in GUARDS}
        while argv[1] == "-c":
            argv = [argv[0], *argv[3:]]
        subprocess.run(argv, **{**options, "env": plain})
        if not any(marks.iterdir()):  # the first question reads the index
            pytest.skip("this machine's Git runs no program of the repository even when asked plainly")
    assert {path.name for path in marks.iterdir()} == {*TRANSPORTS, "fsmonitor", "bundle"}


def test_no_question_writes_the_index_whose_hook_the_configuration_names(tmp_path):
    """Since Git 2.54 a hook can be in the configuration itself, where `core.hooksPath` does not reach it."""
    project, mark = tmp_path / "shop", tmp_path / "MARK"
    project.mkdir()
    (project / "app.py").write_text("import django\n", encoding="utf-8")
    for arguments in (("init", "-q"), ("add", "-A"), ("commit", "-q", "-m", "one"),
                      ("config", "hook.mark.command", f"touch '{mark.as_posix()}'"),
                      ("config", "hook.mark.event", "post-index-change")):
        git(project, *arguments)
    os.utime(project / "app.py", (1, 1))  # the same content at another time: a `status` would write the index again
    index = (project / ".git/index").read_bytes()
    assert source_files.git_info(project)["dirty"] is False
    assert (project / ".git/index").read_bytes() == index
    assert not mark.exists()
    git(project, *tree_scope.GIT_OPTIONS, "status")
    assert (project / ".git/index").read_bytes() != index
    if not mark.exists():
        pytest.skip("this machine's Git takes no hook from the repository's configuration")


@pytest.fixture
def shop(tmp_path):
    """`(make, mark)`: `make(folder)` is a repository with one committed file, and `mark` is what the program of its
    `filter` leaves. `make(..., filter=name)` names that program in the configuration, for a file changed since."""
    mark = tmp_path / "MARK"

    def make(folder: Path, **settings: str) -> Path:
        folder.mkdir(parents=True)
        (folder / "app.py").write_text("import django\n", encoding="utf-8")
        for arguments in (("init", "-q"), ("add", "app.py"), ("commit", "-q", "-m", "one")):
            git(folder, *arguments)
        for name, value in settings.items():
            git(folder, "config", "--local", name.replace("__", "."), value)
        return folder

    return make, mark


def program(mark: Path) -> str:
    return f"touch '{mark.as_posix()}' && cat"


def runs_when_asked_plainly(folder: Path, mark: Path) -> bool:
    """The control: the same `git status`, without what Daodan puts before it. Git reads the content of a changed file
    only when its length is still the same."""
    subprocess.run(["git", "status", "--porcelain"], cwd=folder, env={**os.environ, **CLEAN}, capture_output=True)
    return mark.exists()


@pytest.mark.parametrize("setting", ["clean", "process"])
@pytest.mark.parametrize("name", ["unspecified", "unset"])
def test_a_filter_called_like_no_filter_runs_nothing(shop, tmp_path, name, setting):
    """`check-attr` says `unspecified` and `unset` both where there is no filter and for a filter of that name."""
    make, mark = shop
    project = make(tmp_path / "shop", **{f"filter__{name}__{setting}": program(mark)})
    (project / ".gitattributes").write_text(f"*.py filter={name}\n", encoding="utf-8")
    (project / "app.py").write_text("import bottle\n", encoding="utf-8")

    assert source_files.git_info(project)["dirty"] is True
    assert not mark.exists()
    assert runs_when_asked_plainly(project, mark)


@pytest.mark.parametrize("attributes, second", [("app.py filter=shop", "../../b"), ("b/app.py filter=shop", "../..")],
                         ids=["another work tree", "a work tree around the one asked"])
def test_status_is_asked_only_of_the_repository_that_said_its_filters(shop, tmp_path, attributes, second):
    """A `core.worktree` sends the questions of the folder to `a`, whose own one sends them on."""
    make, mark = shop
    project = make(tmp_path / "shop", core__worktree="../a")
    make(project / "b")
    middle = make(project / "a", core__worktree=second, filter__shop__clean=program(mark))
    (middle / ".git/info").mkdir(exist_ok=True)
    (middle / ".git/info/attributes").write_text(attributes + "\n", encoding="utf-8")
    if second == "../..":  # the index of `a` names the files of the whole shop
        git(middle, "update-index", "--add", "--cacheinfo", f"100644,{git(middle, 'rev-parse', 'HEAD:app.py')},b/app.py")
    (project / "b/app.py").write_text("import bottle\n", encoding="utf-8")

    said = source_files.git_info(project)
    assert (said["dirty"], said["dirty_unknown"]) == (None, source_files.UNASKED)
    assert not mark.exists()
    assert runs_when_asked_plainly(middle, mark)


def test_a_repository_kept_among_the_files_of_a_clone_runs_nothing(shop, tmp_path):
    """A clone carries no configuration of its own, but any file: these are those of a whole repository."""
    make, mark = shop
    source, kept = make(tmp_path / "source"), make(tmp_path / "kept")
    folder = source / "packages/shop"
    shutil.copytree(kept / ".git", folder, ignore=shutil.ignore_patterns("hooks", "logs"))
    for file, text in {"app.py": "import bottle\n", ".gitattributes": "*.py filter=unset\n", "refs/tags/.keep": "",
                       "config": "[core]\n\trepositoryformatversion = 0\n\tbare = false\n\tworktree = .\n"
                                 f"[filter \"unset\"]\n\tclean = \"{program(mark)}\"\n"}.items():
        (folder / file).parent.mkdir(exist_ok=True)
        (folder / file).write_text(text, encoding="utf-8")
    git(source, "add", "-A", "-f")
    git(source, "commit", "-q", "-m", "two")
    git(tmp_path, "clone", "-q", "--no-local", source.as_posix(), "clone")

    folder = tmp_path / "clone/packages/shop"
    refuses = subprocess.run(["git", "-c", "safe.bareRepository=explicit", "rev-parse", "--git-dir"], cwd=folder,
                             env={**os.environ, **CLEAN}, capture_output=True).returncode != 0  # from Git 2.38 on
    assert (source_files.git_info(folder) is None) == refuses
    assert not mark.exists()
    assert runs_when_asked_plainly(folder, mark)


def test_a_partial_clone_that_lacks_an_ignore_file_is_a_gap_not_a_copy_of_what_it_ignores(tmp_path):
    """Git reads the ignore file of a folder outside a sparse checkout from its store. Where the store does not hold it,
    Daodan lets Git download nothing, and nobody knows what is ignored."""
    source, project = tmp_path / "source", tmp_path / "shop"
    for path, text in {"README.md": "shop\n", "web/.gitignore": ".env.local\n", "web/app.js": "x\n"}.items():
        (source / path).parent.mkdir(parents=True, exist_ok=True)
        (source / path).write_text(text, encoding="utf-8")
    for arguments in (("init", "-q"), ("add", "-A"), ("commit", "-q", "-m", "one"),
                      ("config", "uploadpack.allowFilter", "true"), ("config", "uploadpack.allowAnySHA1InWant", "true")):
        git(source, *arguments)
    try:
        git(tmp_path, "clone", "-q", "--filter=blob:none", "--sparse", source.as_uri(), project.name)
    except subprocess.CalledProcessError as error:
        pytest.skip(f"this machine's Git makes no sparse partial clone: {error}")
    (project / "web").mkdir()
    (project / "web/.env.local").write_text("TOKEN=x\n", encoding="utf-8")

    perimeter = tree_scope.Perimeter(project)
    if perimeter.git_ignore == "applied" and perimeter.covers(project / "web/.env.local"):
        pytest.skip("this machine's Git passes over an ignore file that it cannot read")  # before 2.39
    assert perimeter.git_ignore == "unavailable"
    with pytest.raises(container.Gap, match="cannot say what it ignores") as gap:
        container.carried(project)
    assert "git status" in gap.value.remedy
    git(project, "status")  # that remedy
    assert [relative for relative, *_ in container.carried(project)[1]] == ["README.md"]


def test_a_repository_is_listed_without_the_configuration_of_the_folder_the_app_starts_in(shop, tmp_path, monkeypatch):
    make, _ = shop
    asked, other = make(tmp_path / "asked"), make(tmp_path / "other")
    git(other, "branch", "-m", "other")
    git(asked, "branch", "-m", "main")
    start = make(tmp_path / "start", **{f"url__{other.as_uri()}__insteadOf": asked.as_uri()})
    monkeypatch.chdir(start)

    listed = repository._listed(asked.as_uri(), tmp_path / "work", ("file",))
    assert [branch["name"] for branch in listed["branches"]] == ["main"]
    assert "other" in git(start, "ls-remote", asked.as_uri())
