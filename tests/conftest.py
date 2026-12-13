"""The suites start no container: snapshots written here and in `snapshot.py` subprocesses find no engine
(`container.find_engine`), unless a smoke run that needs a real one is asked (`DAODAN_*_SMOKE=1`).

The grammars are placed once per process, by its first parse (`languages._treesitter._ensure_grammars`), and again
by the first parse after a `get_parser.cache_clear()`: here, before each test and its fixtures, so none places them
under its own shared folder and fake network (`DAODAN_SHARED_DIR` and `getaddrinfo` of the egress tests, `open_url`
of the .NET recorder's) and leaves the tests after it in the process without a parser (their languages would read
`unavailable`)."""
import os
import shutil
import sys
from pathlib import Path

import pytest

if not any(name.startswith("DAODAN_") and name.endswith("_SMOKE") and value == "1"
           for name, value in os.environ.items()):
    os.environ.setdefault("DAODAN_CONTAINER", "off")
    # The owner's own setting must not move what the suites isolate through LOCALAPPDATA or XDG_CACHE_HOME into the
    # real shared folder; `tests/test_shared_dir.py` sets it where it tests it. A smoke run keeps it: it uses the
    # real engine, which is where the setting put it.
    os.environ.pop("DAODAN_SHARED_DIR", None)


@pytest.hookimpl(tryfirst=True)
def pytest_runtest_setup(item):
    """Before the fixtures of `item`, a module's own too: a test that cleared the loader left the placement to the
    next parse, which places under the folder and the network of whatever test makes it."""
    from daodan.core.languages import _treesitter
    _treesitter.get_parser("python")


@pytest.fixture(autouse=True)
def _forgotten_answers(tmp_path, monkeypatch):
    """The answers and requests of an analysis (`egress`) are not carried from one test to the next, and a test reads
    and writes them in its own folder, never in the user's shared one, unless it names one (`DAODAN_SHARED_DIR`)."""
    from daodan.core import egress
    monkeypatch.setattr(egress, "shared_cache_dir",
                        lambda: Path(os.environ.get("DAODAN_SHARED_DIR") or tmp_path / "egress-shared"))

    def forget():
        module = sys.modules.get("daodan.core.egress")
        if module is not None:
            module.PENDING.clear()
            module.WHERE.clear()
            for name in (module.PENDING_FILE, module.SESSION_FILE):  # the files the processes of an analysis share
                (module.shared_cache_dir() / name).unlink(missing_ok=True)
    forget()
    yield
    forget()


@pytest.fixture(autouse=True)
def _forgotten_commands():
    """The commands and the choice a project with no project file keeps in the process (`commands.HELD`) are not
    carried from one test to the next."""
    yield
    module = sys.modules.get("daodan.core.commands")
    if module is not None:
        module.HELD.clear()


@pytest.fixture(autouse=True)
def _forgotten_failures():
    """What `stack_analyser` remembers of a failed install is not carried from one test to the next."""
    yield
    module = sys.modules.get("daodan.core.stack_analyser")
    if module is not None:
        module._failed.clear()


@pytest.fixture(autouse=True)
def _no_release(request, monkeypatch):
    """A test reaches no download of the stack-analyser release nor of Daodan's Node: without `real_stack` their install
    is a `Gap`, as for a machine with no network, and the process remembers the release's (`stack_analyser._failed`) as
    it does there. The tests of the install itself (`stack_analyser.cli`, `node`) and of the real proof use the real
    ones."""
    module = sys.modules.get("daodan.core.stack_analyser")
    if (module is not None and not getattr(module.cli, "real", False)
            and request.module.__name__ not in ("test_codebase_map_stack_analyser", "test_codebase_map_host_programs")):
        from daodan.core.container import Gap

        def absent(*_project):
            raise Gap("no stack-analyser release in this test", "the test takes `real_stack` to recognize with the real one")

        monkeypatch.setattr(module, "cli", absent)
        monkeypatch.setattr(module, "node", absent)
        monkeypatch.setitem(module._failed, "cli", Gap("no stack-analyser release in this test", "take `real_stack`"))


@pytest.fixture(scope="module")
def real_stack():
    """The real stack-analyser release for the tests of a module that assert what a project shows: `stack_analyser.cli`
    and `node` are the release named by `DAODAN_STACK_ANALYSER` and the `node` of PATH (the image of `tests/modal_pytest.py`
    has both). A class or module setup that recognizes asks for it too. Without the release the tests are skipped: the
    recogniser is the release, and nothing stands in for what it recognizes."""
    release = os.environ.get("DAODAN_STACK_ANALYSER")
    program = shutil.which("node")
    if not release and os.environ.get("DAODAN_CI_PACKAGES_SMOKE") == "1":
        # The Kiri VM has neither asset preinstalled. Use Daodan's own pins and checksum checks.
        from daodan.core import stack_analyser
        release, program = stack_analyser._installed(Path.cwd())
    if not (release and program):
        pytest.skip("il riconoscimento vero gira dove c'è il rilascio (tests/modal_pytest.py)")
    from daodan.core import stack_analyser

    def cli():
        return Path(release)

    cli.real = True
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(stack_analyser, "cli", cli)
        patch.setattr(stack_analyser, "node", lambda project: Path(program))
        yield


@pytest.fixture
def secretlint_token(tmp_path, monkeypatch):
    """A synthetic token detected by Modal's pinned Secretlint or by the offline stand-in."""
    import hashlib
    from daodan.core import secret_mask

    if release := os.environ.get("DAODAN_SECRETLINT"):
        program = Path(release).resolve()
        assert secret_mask._sha256(program) in {digest for _, digest in secret_mask.ASSETS.values()}
        token = "ghp_" + hashlib.sha256(b"synthetic map fixture").hexdigest()[:36]
    else:
        import fake_secretlint
        program = fake_secretlint.install(tmp_path / "tool")
        token = f"{fake_secretlint.BEGIN}fixture{fake_secretlint.END}"
    monkeypatch.setattr(secret_mask, "executable", lambda: program)
    return token


@pytest.fixture
def live_llm_env(tmp_path):
    """Isolated environment wired to `.mukade/endpoints.json` for opt-in `@pytest.mark.live_llm` tests."""
    import llm_gateway

    if not llm_gateway.live_enabled():
        pytest.skip(f"set {llm_gateway.LIVE_FLAG_ENV}=1 and {llm_gateway.KEY_ENV} to run live LLM tests")
    mukade = llm_gateway.find_mukade()
    if not mukade:
        pytest.skip("mukade CLI not found (run `python tests/llm_gateway.py setup` or use `modal_pytest.py --live-llm`)")
    staged = llm_gateway.stage_data_dir(tmp_path / "mukade-data")
    return llm_gateway.mukade_env(mukade_path=mukade, data_dir=staged)


@pytest.fixture
def live_llm_engine(live_llm_env):
    """`MukadeRemote` engine bound to the fast portable profile (`janura-fast`) for opt-in live tests."""
    import llm_gateway

    return llm_gateway.remote_engine(
        llm_gateway.FAST_PROFILE,
        environment=live_llm_env,
        data_dir=Path(live_llm_env["MUKADE_DATA_DIR"]),
    )
