"""Daodan's bundled stack recognizer, installed on first use and started outside the analysed project.

The release is a Node program (`package/dist/cli.mjs` of its `.tgz`): the recogniser of the project's technologies,
based on Specfy's. A project's files are its data, so it runs in a folder of its own outside every project, in
Daodan's own pinned Node, with the project named only by its argument and without the caller's `NODE_` variables
(`NODE_OPTIONS` and `NODE_PATH` lead Node to code of the caller's choosing). The perimeter Daodan computed goes in a
file of that folder, not on the command line. Nothing of the folder outlives the run.
"""
from __future__ import annotations

import contextlib
import functools
import json
import os
import subprocess
import sys
import tarfile
import tempfile
import threading
from pathlib import Path

from daodan.core import confinement
from daodan.core.analysis_services import Gap

VERSION = "1.27.6-daodan.44"
ARCHIVE = Path(__file__).resolve().parents[1] / "data" / "mercury.tgz"
SHA256 = "367606260e514528d849b8f6ac7fef04794040a86dd3b8c1021153afeb7cb6d6"  # of the `.tgz` above
PROGRAM = "package/dist/cli.mjs"  # in the archive
ECOSYSTEMS = {"npm": "npm", "python": "pypi", "rust": "crates", "golang": "go", "ruby": "rubygems", "php": "composer",
              "docker": "docker", "githubAction": "github-actions", "terraform": "terraform",
              "terraform.resource": "terraform-resource", "deno": "deno", "nuget": "nuget", "maven": "maven",
              "pub": "pub", "hex": "hex", "swiftpm": "swiftpm", "conan": "conan", "jsr": "jsr"}
TIMEOUT = 300  # seconds for one project, start included; the real run time is not measured yet
MAX_HEAP_MIB = 1024  # V8 old space on the host. A killed Node is a failed checker, never an empty stack.
HEAP_OPTION = f"--max-old-space-size={MAX_HEAP_MIB}"
MAX_OUTPUT_BYTES = 16 * 1024 * 1024  # bound the JSON before expanding it into Python objects
MAX_ITEMS = 100_000  # all lists across the whole component tree, before normalization
UNSET = ("NODE_", "NPM_CONFIG_")  # what Node and npm read as options, module paths or config
_failed: dict[str, Gap] = {}  # an install that failed, by tool: it is not tried again in this process
_failed_lock = threading.Lock()
_INSTALL_LOCK = threading.Lock()


def _remembered(function):
    """`function` that, once it raised a `Gap`, raises that same `Gap` again without trying: an install that failed
    (no network, no disk) would otherwise be retried, with its waits, at every scan. Daodan serves from one process,
    so analyzing again returns the same `Gap`: its remedy, completed once when it is stored, says to restart."""
    @functools.wraps(function)
    def wrapper(*arguments):
        with _failed_lock:
            remembered = _failed.get(function.__name__)
        if remembered is None:
            try:
                return function(*arguments)
            except Gap as gap:
                gap.remedy += "; this process remembers the failure, so restart Daodan before analyzing again"
                with _failed_lock:
                    _failed[function.__name__] = gap
                    remembered = gap
        raise remembered.with_traceback(None)  # a stored exception's traceback grows at each raise

    def _clear():
        with _failed_lock:
            _failed.pop(function.__name__, None)
        getattr(function, "cache_clear", int)()

    wrapper.cache_clear = _clear
    return wrapper


def verified_archive() -> Path:
    """The same checksum protects the host CLI and the readers staged for Kiri."""
    from daodan.core import engine_tools
    if engine_tools._sha256(ARCHIVE) != SHA256:
        raise ValueError(f"checksum mismatch for {ARCHIVE.name}")
    return ARCHIVE


@_remembered
@functools.cache
def cli() -> Path:
    """Unpack the verified CLI from Daodan's own package into the shared tool folder on first use."""
    from daodan.core import engine_tools

    def fill(partial: Path) -> None:
        engine_tools.unpack(verified_archive(), partial)
        if not (partial / PROGRAM).is_file():
            raise ValueError(f"archive is missing {PROGRAM}")

    try:
        home = engine_tools.shared_engine_dir("stack-analyser") / f"{VERSION}-{SHA256[:16]}"
        if not (home / ".installed").is_file():
            print(f"installing Mercury {VERSION} into {home} (first use)", file=sys.stderr, flush=True)
            engine_tools.publish(home, fill, VERSION)
    except (OSError, ValueError, EOFError, tarfile.TarError) as error:
        raise Gap(f"Mercury {VERSION} could not be installed: {error}",
                  "check the shared folder permissions and free space, or reinstall Daodan") from error
    if not (home / PROGRAM).is_file():
        raise Gap(f"Mercury {VERSION} is installed without {PROGRAM}",
                  f"remove {home}, then analyze again")
    return home / PROGRAM


@_remembered
def node(project: Path) -> Path:
    """The executable of Daodan's own pinned Node, installed on first use. `Gap` when it cannot be had."""
    from daodan.core import engine_tools
    from daodan.core.indexers import runtime
    try:
        return runtime.node(project) / engine_tools.executable_name("node")
    except runtime.Unavailable as error:
        raise Gap(error.reason, error.install) from error
    except ValueError as error:  # `DAODAN_SHARED_DIR` that is not absolute
        raise Gap(f"Node could not be installed: {error}", "fix DAODAN_SHARED_DIR, then analyze again") from error
    except OSError as error:
        raise Gap(f"Node could not be installed: {error}", "check the connection to nodejs.org, then analyze again") \
            from error


def _installed(project: Path) -> tuple[Path, Path]:
    """`cli()` and `node(project)`, the release first: without it Node is not downloaded. A first install's lines go to
    stderr: the stdio MCP server and `snapshot.py hook` reach a run, and their stdout is a protocol stream."""
    with _INSTALL_LOCK, contextlib.redirect_stdout(sys.stderr):
        script = cli()
        return script, node(project)


def command(node: Path, cli: Path, project: Path, output: Path, perimeter: Path) -> list[str]:
    """The command line of one run. `perimeter` names the file of the folders to skip and the paths to ignore."""
    return [str(node), HEAP_OPTION, str(cli), str(project), "--output", str(output), "--evidence-only",
            "--perimeter", str(perimeter)]


def _environment() -> dict:
    from daodan.core import engine_tools
    try:
        added = engine_tools.node_environment()
    except (OSError, ValueError) as error:
        raise Gap(f"Daodan's cache folder for Node could not be used: {error}",
                  "fix DAODAN_SHARED_DIR or free space on that drive, then analyze again") from error
    return {key: value for key, value in os.environ.items() if not key.upper().startswith(UNSET)} | added


def _write(path: Path, content, what: str) -> Path:
    """`content` as UTF-8 JSON in `path`, in the run's own folder. `Gap` when it cannot be written."""
    try:
        path.write_bytes(json.dumps(content, ensure_ascii=False).encode("utf-8"))
    except UnicodeError as error:  # a lone surrogate: a manifest's `\ud800`, a file name that is not UTF-8
        raise Gap(f"Mercury's {what} could not be written: one holds text that is not valid Unicode",
                  "rename the file or folder whose name is not valid UTF-8, or fix the manifest string that holds a "
                  "lone surrogate, then analyze again") from error
    except OSError as error:
        raise Gap(f"Mercury's {what} could not be written: {error}",
                  f"free space on the drive of {tempfile.gettempdir()}, then analyze again") from error
    return path


@contextlib.contextmanager
def _folder():
    """The run's own folder, removed with its content when the run ends. `Gap` when it cannot be made."""
    try:
        made = tempfile.TemporaryDirectory(prefix="daodan-stack-")
    except OSError as error:
        raise Gap(f"Mercury's folder could not be made: {error}",
                  f"free space on the drive of {tempfile.gettempdir()}, then analyze again") from error
    failed = False
    try:
        # The folder's own name: Windows may give TEMP as a short one (`RUNNER~1`), which `read_source` takes for a swap.
        yield Path(made.name).resolve()
    except BaseException:
        failed = True
        raise
    finally:
        try:
            made.cleanup()
        except OSError as error:
            if not failed:
                raise Gap("Mercury's temporary files could not be removed",
                          f"check permissions and remove {made.name}") from error


def _start(argv: list[str], folder: Path) -> subprocess.CompletedProcess:
    """One run of the release in `folder`, with its environment. `Gap` on a timeout or when it cannot start."""
    try:
        # Diagnostics can repeat both the size and the private contents of a broken manifest.
        return subprocess.run(argv, cwd=folder, env=_environment(), stdin=subprocess.DEVNULL,
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=TIMEOUT)
    except subprocess.TimeoutExpired as error:
        raise Gap(f"Mercury gave no answer within {TIMEOUT} s",
                  "check a smaller project, or leave out its large folders") from error
    except OSError as error:
        raise Gap(f"Mercury could not start: {error}", "check Node in Daodan's tool folder") from error


def _answer(ended: subprocess.CompletedProcess, output: Path):
    """The JSON the release wrote to `output`. `Gap` on a failure or an output that is not JSON."""
    remedy = "check the available memory, or analyze a smaller project"
    if ended.returncode:
        raise Gap(f"Mercury failed (exit {ended.returncode}, Node heap limit {MAX_HEAP_MIB} MiB)", remedy)
    try:
        read = confinement.read_source(output.parent, output, MAX_OUTPUT_BYTES)
        if read is None:
            raise Gap(f"Mercury's output exceeds {MAX_OUTPUT_BYTES} bytes", remedy)
        return json.loads(read[1])
    except OSError as error:
        raise Gap(f"Mercury wrote no readable output ({error})", remedy) from error
    except (ValueError, RecursionError) as error:
        raise Gap("Mercury's output is not JSON", remedy) from error


def _check_size(answer: dict) -> None:
    lockfiles = answer.get("lockfiles")
    rows = [lock["packages"] for lock in (lockfiles if isinstance(lockfiles, list) else ())
            if isinstance(lock, dict) and isinstance(lock.get("packages"), list)]
    if sum(map(len, rows)) > MAX_ITEMS:  # Mercury stops at the same number, and names the files it left out
        raise Gap(f"stack-analyser's output exceeds {MAX_ITEMS} locked packages", "analyze a smaller project")
    pending = [answer]
    count = 1
    while pending:
        component = pending.pop()
        if not isinstance(component, dict):
            continue  # stack_recognition reports malformed evidence
        for field in ("evidence", "declarations", "mentions", "hostHints", "hostGaps", "lockfiles", "childs",
                      "managerFiles", "nodeLocks", "toolchains", "readerGaps", "nodes", "edges", "roots", "nonRegistry",
                      "extraComplete", "conditional", "markers"):
            items = component.get(field)
            if isinstance(items, list):
                count += len(items)
                if count > MAX_ITEMS:
                    raise Gap(f"Mercury's output exceeds {MAX_ITEMS} items", "analyze a smaller project")
                if field in ("childs", "nodeLocks", "lockfiles"):
                    pending.extend(items)


def run(project: Path, *, skip_dirs: tuple[str, ...] = (), ignore: tuple[str, ...] = ()) -> dict:
    """The release's JSON for `project`. The perimeter (`skip_dirs`, always passed, and `ignore`) is written as UTF-8
    JSON in the run's own folder. On a failure, a timeout or an output that is not a JSON object: `Gap`."""
    project = Path(project).resolve()
    script, program = _installed(project)
    with _folder() as folder:
        output = folder / "output.json"
        perimeter = _write(folder / "perimeter.json", {"skipDirs": list(skip_dirs), "ignore": list(ignore)}, "perimeter")
        answer = _answer(_start(command(program, script, project, output, perimeter), folder), output)
        if not isinstance(answer, dict):
            raise Gap("Mercury's output is not JSON: expected a JSON object",
                      "remove the release in Daodan's tool folder to install it again")
        _check_size(answer)
        return answer


def npm_aliases(requests: list[tuple[str, str]]) -> list[dict | None]:
    """Parse a batch of aliases for the standalone manifest reader without opening a project."""
    if len(requests) > MAX_ITEMS:
        raise Gap(f"npm alias batch exceeds {MAX_ITEMS} items", "analyze a smaller project")
    with _folder() as folder:
        script, program = _installed(folder)
        source = _write(folder / "requests.json", requests, "npm aliases")
        output = folder / "targets.json"
        argv = [str(program), HEAP_OPTION, str(script), "--npm-aliases", str(source), "--output", str(output)]
        targets = _answer(_start(argv, folder), output)
        if not isinstance(targets, list) or len(targets) != len(requests):
            raise Gap("invalid npm alias results", "reinstall Daodan's Mercury")
        return targets


def _export(option: str):
    with _folder() as folder:
        output = folder / "catalogue.json"
        script, program = _installed(folder)  # no project: Node's install is the one of the empty run folder
        return _answer(_start([str(program), HEAP_OPTION, str(script), option, str(output)], folder), output)


def catalogue() -> list[dict]:
    """Only technology rules. An input to a reader is not itself a sign."""
    answer = _export("--catalogue")
    if not isinstance(answer, list):
        raise Gap("Mercury's catalogue is not a JSON array",
                  "remove the release in Daodan's tool folder to install it again")
    return answer


def inventory_catalogue() -> dict:
    """Both the rules and the selectors of the shipped readers, without opening a project."""
    answer = _export("--inventory")
    if not isinstance(answer, dict):
        raise Gap("Mercury's inventory is not a JSON object", "reinstall Daodan's Mercury")
    return answer
