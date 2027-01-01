"""What every indexer run shares: the engine pass's pinned Node install, the downloads it allows, its outcome.

Pinned host Node installs on first use into the shared directory (`resolve_edges.shared_engine_dir`), published
whole, with one log line and no question. Every indexer starts only with its `MIN_FREE` of memory free, the peak
measured on a benchmark case rounded up to 256 MB, and Daodan downloads nothing with less than 1 GB free on the
shared directory's drive.

The outcome is the contract `code_graph` reads, `{"indexes", "indexer", "runs"}`. Without an index it also
holds `state` and `reason`: `unavailable` with `install`, what to do (no download, not enough memory or disk),
or `failed` with the stderr tail of the last run and `errors`, how many `ERROR` lines the indexer wrote.
"""
from __future__ import annotations

import contextlib
import http.client
import os
import shutil
import subprocess
from pathlib import Path

from daodan.core import code_graph
from daodan.core import resolve_edges as rx
from daodan.core.engine_tools import publish

MIN_DISK = 2**30
NODE_VERSION = "v22.23.4"  # nodejs.org; the host's Node, for stack-analyser
NODE_PLATFORMS = {"win-x64": "win-x64", "win-arm64": "win-arm64", "linux-x64": "linux-x64",
                  "linux-arm64": "linux-arm64", "osx-x64": "darwin-x64", "osx-arm64": "darwin-arm64"}
# Official SHA-256 digests from https://nodejs.org/dist/v22.23.4/SHASUMS256.txt (pinned offline, never fetched same-origin).
NODE_SHA256 = {
    "node-v22.23.4-win-x64.zip": "cbc74b5e0982c9dbb41525fd8fb5dcd32fbee237863f7829072f4639a1ce5f20",
    "node-v22.23.4-win-arm64.zip": "a8b8cd79cbbb3062435f449591d98dd63730bbbf30ce2d7cc3a6376c236cb111",
    "node-v22.23.4-linux-x64.tar.gz": "b8492284c76a54baf58d61668dd0e41ee0fc98adabf9503d30f05d08f55b4406",
    "node-v22.23.4-linux-arm64.tar.gz": "f7a1e486dbc8b286847815b477d4fb5e9fb963ed4489c3e1588853d685f589f9",
    "node-v22.23.4-darwin-x64.tar.gz": "efcc2b0db6f94bf53eddb038fe2b370277a042bd29e4f19b8f8e23598795b819",
    "node-v22.23.4-darwin-arm64.tar.gz": "c9e1dbc748b33ed2d14f42445191ecaf14c56259c7a9a26d0042c49ec2b66428",
}
_NODE_ENV_STRIP = ("NODE_", "NPM_CONFIG_")


class Unavailable(Exception):
    """An indexer that cannot run here: `reason`, and `install`, what to do about it."""

    def __init__(self, reason: str, install: str):
        super().__init__(reason)
        self.reason, self.install = reason, install


class Tool:
    """A host tool at its pinned version, installed once on first use (`_install`)."""

    def __init__(self, project_dir: Path, name: str, version: str):
        self.project_root = Path(project_dir).resolve()
        self.name, self.version = name, version
        self.install_root = rx.shared_engine_dir(name)

    def home(self) -> Path:
        return self.install_root / self.version

    def installed(self) -> bool:
        return (self.home() / ".installed").is_file()

    def _install(self, home: Path, fill) -> None:
        """Fill a sibling directory, then publish it whole, so an interrupted install leaves nothing usable.

        Each install fills its own: the pass and a worker may install one release at once; the first published
        stays and the other's is dropped."""
        if (home / ".installed").is_file():
            return
        print(f"installing {self.name} {self.version} into {home} (first use)", flush=True)
        publish(home, fill, self.version)


def memory(name: str, min_free: int) -> None:
    free = rx.free_memory()
    if free is not None and free < min_free:
        raise Unavailable(f"{free / 2**30:.1f} GB of memory free; {name} starts with at least "
                          f"{min_free / 2**30:.1f} GB", "close other programs to free memory, then analyze again")


def room() -> None:
    """Before a download: nothing is downloaded with less than 1 GB free on the shared directory's drive."""
    cache = rx.shared_cache_dir()
    existing = next((path for path in (cache, *cache.parents) if path.exists()), Path(cache.anchor))
    free = shutil.disk_usage(existing).free
    if free < MIN_DISK:
        raise Unavailable(f"{free / 2**30:.1f} GB free on the drive of {cache}; Daodan downloads nothing with "
                          "less than 1 GB", f"free at least 1 GB on the drive of {cache}, then analyze again")


def excerpt(text: str) -> str:
    """A long error kept to its start, where a crash states its cause, and to its end."""
    text = (text or "").strip()
    return text if len(text) <= 800 else f"{text[:300].rstrip()}\n...\n{text[-400:].lstrip()}"


@contextlib.contextmanager
def fetching(what: str, source: str):
    """A download or install that fails, or a checksum that does not match, as `unavailable`."""
    try:
        yield
    except subprocess.CalledProcessError as error:
        detail = error.stderr or error.stdout or ""
        detail = excerpt(detail.decode("utf-8", "replace") if isinstance(detail, bytes) else detail)
        raise Unavailable(f"{what} could not be installed (exit code {error.returncode}): {detail}",
                          f"check the network: Daodan installs {what} from {source}") from error
    except (OSError, ValueError, http.client.HTTPException, subprocess.SubprocessError) as error:
        raise Unavailable(f"{what} could not be downloaded: {error}",
                          f"check the network: Daodan downloads {what} from {source}") from error


def environment(*paths: Path, **variables: str) -> dict:
    """A Node tool's environment: `paths` first on the PATH, `variables` set, npm's and Node's caches in the
    shared directory, with inherited `NODE_*` and `NPM_CONFIG_*` stripped so caller hooks cannot inject code."""
    clean = {key: value for key, value in os.environ.items() if not key.upper().startswith(_NODE_ENV_STRIP)}
    return {**clean, **rx.node_environment(), **variables,
            "PATH": os.pathsep.join([*(str(path) for path in paths), os.environ.get("PATH", "")])}


def node_directory(home: Path) -> Path:
    """Where Node's release, unpacked in `home`, keeps `node` and `npm`."""
    top = Path(home) / f"node-{NODE_VERSION}-{NODE_PLATFORMS[rx._platform()]}"
    return top if os.name == "nt" else top / "bin"


def _release(asset: str, partial: Path) -> Path:
    """Node's `asset` at the pinned release, downloaded into `partial`, checked against `NODE_SHA256`."""
    expected = NODE_SHA256.get(asset)
    if not expected:
        raise ValueError(f"{asset} is not in NODE_SHA256 for Node {NODE_VERSION}")
    base = f"https://nodejs.org/dist/{NODE_VERSION}/"
    return rx.download(base + asset, partial / asset, sha256=expected)


def node(project_dir: Path) -> Path:
    """The directory of Node at the pinned release, installed once, checked against `NODE_SHA256`."""
    tool = Tool(project_dir, "node", NODE_VERSION)
    asset = f"node-{NODE_VERSION}-{NODE_PLATFORMS[rx._platform()]}.{'zip' if os.name == 'nt' else 'tar.gz'}"

    def fill(partial: Path) -> None:
        archive = _release(asset, partial)
        rx.unpack(archive, partial)
        archive.unlink()

    if not tool.installed():
        room()
        with fetching(f"Node {NODE_VERSION}", "nodejs.org"):
            tool._install(tool.home(), fill)
    return node_directory(tool.home())


def clear(work_dir: Path, name: str) -> None:
    """The index files an earlier run left in `work_dir`, so only this run's are read."""
    for stale in Path(work_dir).glob(f"{name}-*.scip"):
        stale.unlink()


def checker_gaps(checker: str, said: str, state: str, path: str, seconds: int) -> list[dict]:
    """A `checker_not_run` gap where the `checker`'s pass over an index that is there did not end well: its own exit
    code (the script's `DAODAN_UNBOUND <code>` in `said`), 124 where GNU timeout stopped it after `seconds`, or none
    where the time limit of its container came first (`state`). 137 is a kill, by that timeout or by the kernel: the
    gap of the memory, where there is one, says which. The index stands: what it says of a member without a name has
    no cause."""
    codes = [line.removeprefix("DAODAN_UNBOUND ") for line in said.splitlines() if line.startswith("DAODAN_UNBOUND ")]
    known = {"124": f"was stopped after {seconds} s", "137": "was killed (code 137)"}
    ended = [known.get(code, f"ended with code {code}") for code in codes if code.isdigit()]
    if state == "timeout" and not ended:
        ended = ["was stopped with its container"]
    return [{"kind": "checker_not_run", "path": path,
             "detail": f"{checker}'s pass {how} in the container: a member the index names nothing at keeps no cause"}
            for how in ended]


def outcome(name: str, version: str, runs: list[dict], gaps: list[dict] | tuple = ()) -> dict:
    out = {"indexes": [[run["index"], run["prefix"]] for run in runs if run.get("index")], "runs": runs,
           "indexer": code_graph.indexer(name, version, runs)}
    if not out["indexes"]:
        last = runs[-1] if runs else {}
        all_gaps = (*gaps, *(gap for run in runs for gap in (run.get("gaps") or ())))
        withheld = list(dict.fromkeys(
            gap["detail"] for gap in all_gaps
            if gap.get("kind") == "output_withheld" and gap.get("detail")
        ))
        if withheld:
            reason = f"{name} output withheld: {'; '.join(withheld)}"
        else:
            tail = excerpt(last.get("stderr_tail") or last.get("stdout_tail") or "")
            reason = f"{name} wrote no index (exit code {last.get('returncode')}): {tail}"
        out.update(state="failed", reason=reason,
                   errors=sum(run.get("stderr_errors") or 0 for run in runs))
    return out


def refused(name: str, version: str, error: Unavailable) -> dict:
    return {"indexes": [], "runs": [], "indexer": {"name": name, "version": version, "seconds": 0, "peak_mb": None},
            "state": "unavailable", "reason": error.reason, "install": error.install}
