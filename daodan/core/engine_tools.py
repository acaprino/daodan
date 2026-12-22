"""What the pass installs on first use into the shared directory, outside every project: indexers
(`shared_engine_dir`), the Go and Rust toolchains, Maven artifacts, and the project's declared Python packages
(`python_environment`), from manifests only and without running the project's code; with the machine's platform
and free memory, which decide what runs."""
from __future__ import annotations

import csv
import hashlib
import http.client
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path, PurePosixPath

from daodan.core.embedding_worker import shared_cache_dir
from daodan.core.indexers import python_prep
from daodan.core.tree_scope import program


def shared_engine_dir(name: str) -> Path:
    """Where Daodan installs a tool on first use, shared across projects."""
    return shared_cache_dir() / "engines" / name


def free_memory() -> int | None:
    """Bytes of memory available to a new process, or None when the system does not say (macOS).

    On Windows the smaller of free physical memory and free commit, since a process gets only what the page file
    can still back, plus what the running engine's machine holds and does not use (`_engine_spare`). On Linux
    `MemAvailable`, which counts the file cache as available.
    """
    if os.name == "nt":
        import ctypes

        class Status(ctypes.Structure):
            _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong),
                        ("total", ctypes.c_ulonglong), ("available", ctypes.c_ulonglong),
                        ("page_total", ctypes.c_ulonglong), ("page_free", ctypes.c_ulonglong),
                        ("virtual_total", ctypes.c_ulonglong), ("virtual_free", ctypes.c_ulonglong),
                        ("extended", ctypes.c_ulonglong)]

        status = Status()
        status.length = ctypes.sizeof(Status)
        if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
            return None
        return min(status.available, status.page_free) + _engine_spare()
    try:
        with open("/proc/meminfo", encoding="ascii") as meminfo:
            return _meminfo(meminfo.read())["MemAvailable"]
    except (OSError, ValueError, KeyError):
        return None


def _meminfo(text: str) -> dict[str, int]:
    """The rows of Linux's `/proc/meminfo` that give a size, in bytes."""
    rows = (row.split() for row in text.splitlines())
    return {row[0].rstrip(":"): int(row[1]) * 1024 for row in rows if row[2:] == ["kB"]}


def _engine_spare() -> int:
    """Bytes Windows gave the WSL 2 machine of this analysis's engine that the machine does not use: the files it
    caches and, for seconds, what was just freed. Windows counts them as used, and a container gets them at once. 0
    where `_engine_machine` has no answer."""
    machine = _engine_machine()
    if machine is None:
        return 0
    cached = machine["MemAvailable"] - machine["MemFree"]
    given = _wsl_machine() - (machine["MemTotal"] - machine["MemAvailable"])
    return max(0, cached, given)


def engine_room() -> int | None:
    """Bytes the WSL 2 machine of this analysis's engine can still give its containers: by default it has half of the
    PC's memory, so it can have less than `free_memory`. None on Linux, where the engine has the host's memory, and
    where `_engine_machine` has no answer."""
    machine = _engine_machine() if os.name == "nt" else None
    return machine and machine["MemAvailable"]


def _engine_machine() -> dict[str, int] | None:
    """`/proc/meminfo` of the WSL 2 machine of this analysis's engine. None where the engine is not running, since
    asking would start the machine, or where it does not answer."""
    from daodan.core import container, node_preparation
    if not node_preparation.engine_running():
        return None
    try:
        answer = container.wsl(*container.distro_argv()[1:], "cat", "/proc/meminfo", timeout=10)
        machine = _meminfo(answer.stdout.decode("ascii"))
        return {key: machine[key] for key in ("MemTotal", "MemFree", "MemAvailable")}
    except (container.Gap, OSError, subprocess.TimeoutExpired, ValueError, KeyError):
        return None


def _wsl_machine() -> int:
    """Bytes of the PC's memory the running WSL 2 machine holds, 0 where `tasklist` does not say. Its process is
    `vmmemWSL`, or on an older Windows `vmmem`, the name of every virtual machine: that one counts when it is alone."""
    tasklist = program("tasklist")  # never the name alone: Windows looks for it in the working directory first
    if tasklist is None:
        return 0
    try:
        listed = subprocess.run([tasklist, "/FI", "IMAGENAME eq vmmem*", "/FO", "CSV", "/NH"], stdin=subprocess.DEVNULL,
                                capture_output=True, timeout=10).stdout.decode("ascii", "ignore")
    except (OSError, subprocess.TimeoutExpired):
        return 0
    rows = [row for row in csv.reader(listed.splitlines()) if len(row) == 5]
    held = [row[-1] for row in rows if row[0] == "vmmemWSL"] or [row[-1] for row in rows]
    # KB, with the separators of the person's language
    return int("".join(filter(str.isdigit, held[0])) or 0) * 1024 if len(held) == 1 else 0


def _platform() -> str:
    """The machine's platform key in Daodan's pins: `win-x64`, `linux-arm64`, `osx-x64` and so on.

    From `sys.platform` and the process's architecture (`PROCESSOR_ARCHITECTURE` on Windows, `os.uname`
    elsewhere). Never from `platform`: it asks Windows through WMI and, when WMI fails, runs `ver` through the
    shell.
    """
    system = {"win32": "win", "linux": "linux", "darwin": "osx"}.get(sys.platform, sys.platform)
    machine = os.environ.get("PROCESSOR_ARCHITECTURE", "") if sys.platform == "win32" else os.uname().machine
    return f"{system}-{'arm64' if machine.lower() in ('arm64', 'aarch64') else 'x64'}"


def node_environment() -> dict:
    """Where npm and Node keep their caches for a process Daodan starts: in the shared directory."""
    cache = shared_cache_dir()
    return {"npm_config_cache": str(cache / "npm-cache"), "NODE_COMPILE_CACHE": str(cache / "node-compile-cache")}


RUST_ANALYZER_RELEASE = "2026-11-09"


# The release's own checksums, per platform key of `_platform()`: (asset, sha256).
RUST_ANALYZER_ASSETS = {
    "win-x64": ("x86_64-pc-windows-msvc.zip", "973ab11e84955a7f8e3cf01ccd98a33f3ecbd6d4a14bf59bb164aa9e831c6fef"),
    "win-arm64": ("aarch64-pc-windows-msvc.zip", "ca0770b76d3881642221d0437f7535e324f22a9499bcd00bbebeb0228617249e"),
    "linux-x64": ("x86_64-unknown-linux-gnu.gz", "8c039b25cb338b3970c731646677a4c9d4e9dd7a92c9ab9ae459c71467fbf4a9"),
    "linux-arm64": ("aarch64-unknown-linux-gnu.gz", "813ca3cec78ac6dab99c7bc9d51e63578f6d401b994ecf29cc0dcad86f9b2cd4"),
    "osx-x64": ("x86_64-apple-darwin.gz", "abf410a54e33e9f8b2d37f76dde8884db86a030d6a9cc70c0e3f87a77c084c5c"),
    "osx-arm64": ("aarch64-apple-darwin.gz", "e43a65008f8f4291320f33c0545dd577ad7623a7407b584a27155833d3722dfb"),
}


GO_VERSION = "1.27.3"


def unpack(archive: Path, destination: Path) -> None:
    """Extract a zip or a gzip tarball into `destination`, rejecting Zip Slip / Tar Slip path escapes."""
    dest_root = Path(destination).resolve()
    dest_root.mkdir(parents=True, exist_ok=True)
    if archive.name.endswith(".zip"):
        import zipfile
        with zipfile.ZipFile(archive) as bundle:
            for member in bundle.infolist():
                target = (dest_root / member.filename).resolve()
                try:
                    target.relative_to(dest_root)
                except ValueError as error:
                    raise ValueError(f"zip member escapes destination: {member.filename!r}") from error
            bundle.extractall(dest_root)
    else:
        import tarfile
        with tarfile.open(archive) as bundle:
            bundle.extractall(dest_root, filter="data")


def executable_name(name: str) -> str:
    return name + (".exe" if os.name == "nt" else "")


RUST_VERSION = "1.99.1"


# The Kotlin Analysis API in standalone mode with the platform it runs on, as KSP publishes it on Maven Central,
# and the compiler that builds `indexers/KotlinAsk.kt` against it, in the container (`indexers.kotlin`): each jar
# pinned by sha256 (read from Maven Central on 27 November 2026, its sha1 checked), beside the sha1 Maven Central
# publishes (`maven_artifact`).
KOTLIN_ANALYSIS = ("com.google.devtools.ksp:symbol-processing-aa:2.3.13",
                   "bd5c5c2971ec5965b547a276d75af7bc4e71adb780e2c8a350a787384887c029")


KOTLIN_RUNTIME = (
    ("com.google.devtools.ksp:symbol-processing-common-deps:2.3.13",
     "0f12165cc06d2cf7bce4012224933785875940712db2d7576efd3ff5eec2ff28"),
    ("org.jetbrains.kotlin:kotlin-stdlib:2.4.21", "bd8250210584cb659847dce9cda660f8e9906e5def7fbebcea93dc6dcb6a88a3"),
    ("org.jetbrains.kotlinx:kotlinx-coroutines-core-jvm:1.10.2",
     "5ca175b38df331fd64155b35cd8cae1251fa9ee369709b36d42e0a288ccce3fd"),
)


KOTLIN_COMPILER = (
    ("org.jetbrains.kotlin:kotlin-compiler-embeddable:2.4.21",
     "ef19419c765e7ac8404465fa026ca8fc4dbb8a822de0fc79aa53c8dce29f1d02"),
    ("org.jetbrains.kotlin:kotlin-build-tools-api:2.4.21",
     "c5cd6a49bd072b529ae10809111c16a7aa0f92147e95d288354017fd65799461"),
    ("org.jetbrains.kotlin:kotlin-stdlib:2.4.21", "bd8250210584cb659847dce9cda660f8e9906e5def7fbebcea93dc6dcb6a88a3"),
    ("org.jetbrains.kotlin:kotlin-script-runtime:2.4.21",
     "a658cf5902a1525a06c264a5e42b437e97a6679ddeef8ca641246f270cf6a013"),
    ("org.jetbrains.kotlin:kotlin-reflect:1.6.10", "3277ac102ae17aad10a55abec75ff5696c8d109790396434b496e75087854203"),
    ("org.jetbrains.kotlin:kotlin-daemon-embeddable:2.4.21",
     "7b3ef24674e5bcffcadfc4e43202ea314194939ecbcdd90a4770b2f1b04e0d07"),
    ("org.jetbrains.kotlinx:kotlinx-coroutines-core-jvm:1.8.0",
     "9860906a1937490bf5f3b06d2f0e10ef451e65b95b269f22daf68a3d1f5065c5"),
    ("org.jetbrains:annotations:13.0", "ace2a10dc8e2d5fd34925ecac03e4988b2c0f851650c94b8cef49ba1bd111478"),
)


KOTLIN_OPT_INS = ("KaExperimentalApi", "KaPlatformInterface", "KaImplementationDetail", "KaIdeApi")


MAVEN_CENTRAL = "https://repo1.maven.org/maven2"


def maven_central_dir() -> Path:
    """The shared Maven-layout store: Coursier's cache of Maven Central, also where Daodan puts its own jars."""
    return shared_cache_dir() / "coursier" / "https" / "repo1.maven.org" / "maven2"


USER_AGENT = "daodan"  # Python's default agent is refused by some hosts: the Temurin API answers 403


def open_url(url: str, timeout: float):
    """A URL opened with Daodan's own agent name."""
    import urllib.request
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": USER_AGENT}), timeout=timeout)


def download(url: str, target: Path, *, sha256: str | None = None, sha1_url: str | None = None) -> Path:
    """Fetch a file into the shared directory through a partial file of its own (another process may fetch the
    same file at once), verified, with three attempts."""
    target.parent.mkdir(parents=True, exist_ok=True)
    last = None
    for attempt in range(3):
        descriptor, name = tempfile.mkstemp(prefix=f".{target.name}.", suffix=".partial", dir=target.parent)
        os.close(descriptor)
        partial = Path(name)
        try:
            expected_sha1 = None
            if sha1_url:
                with open_url(sha1_url, timeout=60) as response:
                    expected_sha1 = response.read().decode("ascii", "replace").split()[0].lower()
            digest_sha256 = hashlib.sha256()
            digest_sha1 = hashlib.sha1() if sha1_url else None
            with open_url(url, timeout=600) as response, partial.open("wb") as handle:
                for chunk in iter(lambda: response.read(1024 * 1024), b""):
                    digest_sha256.update(chunk)
                    if digest_sha1 is not None:
                        digest_sha1.update(chunk)
                    handle.write(chunk)
            if expected_sha1 and digest_sha1 is not None and digest_sha1.hexdigest() != expected_sha1:
                raise ValueError(f"checksum mismatch for {url}")
            if sha256 and digest_sha256.hexdigest() != sha256:
                raise ValueError(f"checksum mismatch for {url}: not the pinned sha256")
            os.replace(partial, target)
            return target
        except (OSError, ValueError, http.client.HTTPException) as error:  # a cut-off body is not an OSError
            last = error
            partial.unlink(missing_ok=True)
            time.sleep(2 * (attempt + 1))
    raise last


def _sha256(path: Path) -> str:
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def maven_artifact(coordinate: str, sha256: str | None = None) -> Path:
    """A Maven artifact's jar: the local Maven repository first, then the shared store, else Maven Central, checked
    with the sha1 Maven Central publishes and, when given, with the pinned `sha256` (a jar on disk too)."""
    group, artifact, version = coordinate.split(":")
    relative = Path(*group.split("."), artifact, version, f"{artifact}-{version}.jar")
    for repository in (Path.home() / ".m2" / "repository", maven_central_dir()):
        if (repository / relative).is_file() and (sha256 is None or _sha256(repository / relative) == sha256):
            return repository / relative
    target = maven_central_dir() / relative
    print(f"downloading {coordinate} into {target.parent}", flush=True)
    url = f"{MAVEN_CENTRAL}/{relative.as_posix()}"
    return download(url, target, sha256=sha256, sha1_url=url + ".sha1")


ENVIRONMENT_MIN_FREE = 3 * 2**30


def python_manifests(project_root: Path, names) -> list[str]:
    """The snapshot's files that declare Python packages: lockfiles, pyproject, setup.cfg, setup.py and requirements
    files, these as the pre-map names them (`premap.requirements.is_requirements`: `requirements-dev.txt`,
    `requirements/base.txt`)."""
    from daodan.core.premap.requirements import is_requirements
    found = []
    for name in names:
        base = PurePosixPath(name).name
        if base in ("pyproject.toml", "uv.lock", "poetry.lock", "setup.cfg", "setup.py") or (
                is_requirements(name) and base.endswith(".txt")):
            if (project_root / name).is_file():
                found.append(name)
    return sorted(found)


def _poetry_requirements(data: dict) -> dict[str, list[str]]:
    """Convert registry constraints with Poetry's own parser before staging the wheel-only container.
    A non-registry source must never fall back to a public package with the same name.
    """
    from packaging.utils import canonicalize_name
    from daodan.core.python_manifests import poetry_tables
    result = {}
    for _, table in poetry_tables(data):
        for name, entries in table.items():
            if name.lower() == "python":
                continue
            lines = result.setdefault(canonicalize_name(name), [])
            for entry in entries if isinstance(entries, list) else [entries]:
                if isinstance(entry, dict) and entry.keys() & {"path", "file", "git", "url", "source"}:
                    continue
                if not isinstance(entry, (str, dict)):
                    continue
                from poetry.core.factory import Factory
                try:
                    lines.append(Factory.create_dependency(name, entry).to_pep_508())
                except (ValueError, TypeError, AttributeError):
                    continue  # An invalid constraint is never an unconstrained dependency.
    return result


def python_inputs(
    project_root: Path,
    manifests: list[str],
    parsed: dict[str, list[str]] | None = None,
    *,
    unreadable: list[tuple[str, str]] | None = None,
) -> dict:
    """Pass the pre-map's pip requirements to the wheel installer. A run without a pre-map uses the same parser.

    setup.cfg and setup.py give the requirements setuptools reads there (`install_requires`, `extras_require`), by
    the pre-map's readers (`python_manifests.setup_cfg`, `setup_keywords`): nothing of setup.py runs, and a computed
    value gives nothing. When `unreadable` is passed, files that fail to read or parse are recorded as `(rel, detail)`."""
    import configparser
    import tomllib
    from daodan.core import confinement, python_manifests as declared
    from daodan.core.premap import requirements
    paths, lines, poetry = [], set(), {}
    for rel in manifests:
        base = PurePosixPath(rel).name
        if base not in ("setup.cfg", "setup.py") and not rel.endswith(".txt"):
            paths.append(rel)
            if base == "pyproject.toml":
                try:
                    path = confinement.safe_subpath(project_root, rel)
                    selected = _poetry_requirements(tomllib.loads(path.read_text(encoding="utf-8-sig")))
                    if selected:
                        poetry[rel] = selected
                except (OSError, ValueError, confinement.ConfinementError) as error:
                    if unreadable is not None:
                        unreadable.append((rel, f"{type(error).__name__}: {error}"))
        elif parsed is not None and rel in parsed:
            lines.update(parsed[rel])
        else:
            try:
                path = confinement.safe_subpath(project_root, rel)
                text = path.read_text(encoding="utf-8-sig", errors="replace")
                if base == "setup.cfg":
                    groups = [items for _where, items in declared.setup_cfg(text)[1]]
                elif base == "setup.py":
                    groups = [items for _where, items in declared.setup_groups(declared.setup_keywords(text))]
                else:
                    lines.update(requirements.wheel_requirements(requirements.read(text).requirements))
                    continue
            except (OSError, ValueError, configparser.Error, confinement.ConfinementError) as error:
                if unreadable is not None:  # by its line, never its text (`build_units.parse_error`)
                    from daodan.core.build_units import parse_error
                    unreadable.append((rel, f"{type(error).__name__}: {parse_error(error)}"))
                continue
            lines.update(item for items in groups if isinstance(items, list) for item in items if isinstance(item, str))
    return {"manifests": paths, "requirements": sorted(lines), **({"poetry": poetry} if poetry else {})}


def _declared_requirements(project_root: Path, manifests: list[str], uv: str) -> list[str]:
    """Use the indexer's wheel-only selection with the host's private uv cache."""
    return python_prep._declared_requirements(project_root, uv=uv, env=python_prep._uv_env(), uv_options=uv_options(),
                                              **python_inputs(project_root, manifests))


UV_VERSION = "0.11.28"  # the pre-map's pin (`premap/uv.py`), the containers' (`preparation.UV`)
# The release's own checksums, per platform key of `_platform()`: (asset, sha256).
UV_ASSETS = {
    "linux-x64": ("uv-x86_64-unknown-linux-gnu.tar.gz",
                  "e490a6464492183c5d4534a5527fb4440f7f2bb2f228162ad7e4afe076dc0224"),
    "linux-arm64": ("uv-aarch64-unknown-linux-gnu.tar.gz",
                    "03e9fe0a81b0718d0bc84625de3885df6cc3f89a8b6af6121d6b9f6113fb6533"),
    "win-x64": ("uv-x86_64-pc-windows-msvc.zip", "0a23463216d09c6a72ff80ef5dc5a795f07dc1575cb84d24596c2f124a441b7b"),
    "osx-arm64": ("uv-aarch64-apple-darwin.tar.gz", "33540eb7c883ab857eff79bd5ac2aa31fe27b595abecb4a9c003a2c998447232"),
    "osx-x64": ("uv-x86_64-apple-darwin.tar.gz", "2ad79983127ffca7d77b77ce6a24278d7e4f7b817a1acf72fea5f8124b4aac5e"),
}


def uv_binary(fetch: bool = True) -> Path | None:
    """uv at Daodan's pin, unpacked once into the shared directory and checked against the release's sha256: never
    the uv on the PATH, from a release Daodan cannot vouch for. With `fetch` False, None until it is installed.
    OSError when it cannot be had."""
    home = shared_engine_dir("uv") / UV_VERSION
    binary = home / executable_name("uv")
    if binary.is_file() or not fetch:
        return binary if binary.is_file() else None
    if _platform() not in UV_ASSETS:
        raise OSError(f"Daodan pins no uv {UV_VERSION} build for {_platform()}")
    asset, digest = UV_ASSETS[_platform()]
    print(f"installing uv {UV_VERSION} into {home} (first use)", flush=True)

    def fill(partial: Path) -> None:
        archive = download(f"https://github.com/astral-sh/uv/releases/download/{UV_VERSION}/{asset}", partial / asset,
                           sha256=digest)
        unpack(archive, partial)
        archive.unlink()
        os.replace(next(partial.rglob(executable_name("uv"))), partial / executable_name("uv"))

    try:
        publish(home, fill, UV_VERSION)
    except (ValueError, StopIteration) as error:
        raise OSError(f"uv {UV_VERSION} was not installed: {error or 'its archive holds no uv'}") from error
    return binary


def publish(home: Path, fill, installed: str) -> None:
    """`fill` a folder of its own beside `home`, then publish it whole as `home`, marked `.installed`: an
    interrupted install leaves nothing usable, and of two at once (the server and the pass, two workers) the first
    published stays and the other's is dropped."""
    home.parent.mkdir(parents=True, exist_ok=True)
    partial = Path(tempfile.mkdtemp(prefix=f".{home.name}.", suffix=".partial", dir=home.parent))
    try:
        fill(partial)
        (partial / ".installed").write_text(installed, encoding="utf-8")
        try:
            os.replace(partial, home)
        except OSError:
            if (home / ".installed").is_file():
                return  # another install published first
            shutil.rmtree(home, ignore_errors=True)  # an interrupted install's
            os.replace(partial, home)
    finally:
        shutil.rmtree(partial, ignore_errors=True)


def uv_options() -> list[str]:
    """What makes a uv run Daodan's own: no configuration file read (the project's, the user's: an index, a mirror
    for the interpreter it downloads, a setting for builds), its cache in Daodan's shared directory, where no wheel
    built elsewhere from a source distribution is found for `--only-binary`. It runs outside the project too."""
    return ["--no-config", "--cache-dir", str(shared_cache_dir() / "uv")]


def _inert(environment: Path) -> None:
    """What an interpreter of `environment` would run as it starts, by `site`'s rules, removed: a `.pth` file's
    import lines, `sitecustomize` and `usercustomize`, code of the packages it holds. uv starts that interpreter at
    each install and the analyzers to ask it its paths: none of the project's environment runs on the host. The
    folders a `.pth` file names stay."""
    for site in [*Path(environment).glob("lib/python*/site-packages"),
                 *Path(environment).glob("lib64/python*/site-packages"),
                 *Path(environment).glob("Lib/site-packages")]:
        for path in site.iterdir():
            if path.name.split(".", 1)[0] in ("sitecustomize", "usercustomize"):
                shutil.rmtree(path) if path.is_dir() else path.unlink()
            elif path.suffix == ".pth" and path.is_file():
                try:
                    lines = path.read_bytes().decode("utf-8-sig").splitlines()
                except UnicodeDecodeError:  # `site` would read it in the locale's encoding: none of it is kept
                    path.unlink()
                    continue
                kept = [line for line in lines if not line.startswith(("import ", "import\t"))]
                if kept != lines:
                    path.write_text("".join(f"{line}\n" for line in kept), encoding="utf-8")


def python_environment(project_root: Path, names, python: str | None = None) -> Path | None:
    """The project's declared Python packages in an environment of the shared directory.

    Built once per set of manifests and interpreter, from wheels only, by Daodan's own
    uv (`uv_binary`, `uv_options`; OSError without it): no package build script and no
    project code runs, and nothing is written into the project; what its interpreter
    would run as it starts is removed (`_inert`). A requirement uv could not install,
    one without a wheel among them, is in its `daodan-environment.json` (`failed`), with
    uv's words.
    The interpreter is Daodan's, else `python`, the Python the project states, which
    uv resolves as `uv sync` does (an installed one that matches, else its download):
    a project that declares no package then gets the interpreter alone, and one uv
    cannot provide fails with uv's words. None when the project declares no package,
    the disk is short or no package could be installed.
    """
    project_root = Path(project_root).resolve()
    manifests = python_manifests(project_root, names)
    if not (manifests or python):
        return None
    uv = str(uv_binary())
    version = python or f"{sys.version_info.major}.{sys.version_info.minor}"
    digest = hashlib.sha256(f"{version}\0{_platform()}\0".encode("utf-8"))
    for name in manifests:
        digest.update(name.encode("utf-8") + b"\0" + (project_root / name).read_bytes() + b"\0")
    destination = shared_cache_dir() / "python" / digest.hexdigest()[:16]
    marker = destination / "daodan-environment.json"
    if marker.is_file():
        _inert(destination)  # one built before it was made inert
        return destination
    destination.parent.mkdir(parents=True, exist_ok=True)
    free = shutil.disk_usage(destination.parent).free
    if free < ENVIRONMENT_MIN_FREE:
        print(f"the project's Python packages were not installed: {free / 2**30:.1f} GB free in "
              f"{destination.parent}, at least {ENVIRONMENT_MIN_FREE / 2**30:.0f} GB are needed", flush=True)
        return None
    requirements = _declared_requirements(project_root, manifests, uv) if manifests else []
    if not (requirements or python):
        return None
    print(f"installing the project's Python packages into {destination} (first use)", flush=True)
    shutil.rmtree(destination, ignore_errors=True)

    _uv_strip_exact = {"UV_CONFIG_FILE", "UV_NO_BINARY", "UV_COMPILE_BYTECODE"}
    uv_env = {key: value for key, value in os.environ.items()
              if not key.upper().startswith(("PIP_", "PYTHON")) and key.upper() not in _uv_strip_exact}

    def run(*arguments, timeout=1800):
        return subprocess.run([uv, *arguments, *uv_options()], cwd=destination.parent, stdin=subprocess.DEVNULL,
                              capture_output=True, text=True, timeout=timeout, env=uv_env)

    failed: list[dict] = []

    def install(*arguments, timeout=1800) -> bool:
        """Wheels only (`--only-binary :all:`): uv builds no source distribution, so none of a package's code runs;
        a requirement it cannot install is recorded with its words."""
        _inert(destination)  # uv starts the environment's interpreter first (`-I`: with `site`)
        done = run("pip", "install", "--python", str(destination), "--only-binary", ":all:", *arguments,
                   timeout=timeout)
        if done.returncode != 0 and arguments[0] != "-r":
            failed.append({"requirement": arguments[0], "cause": " ".join(done.stderr.split())[-400:]})
        return done.returncode == 0

    made = run("venv", str(destination), "--python", version)
    if made.returncode != 0:
        if python:
            raise subprocess.SubprocessError(f"uv could not provide Python {python}: {made.stderr.strip()[-400:]}")
        return None
    installed = len(requirements)
    if requirements:
        listed = destination / "daodan-requirements.txt"
        listed.write_text("\n".join(requirements) + "\n", encoding="utf-8")
        if not install("-r", str(listed)):
            # One package without a wheel must not cost the others.
            installed = sum(1 for requirement in requirements if install(requirement, timeout=600))
    _inert(destination)
    if installed == 0 and not python:
        shutil.rmtree(destination, ignore_errors=True)
        return None
    marker.write_text(json.dumps({"manifests": manifests, "requirements": len(requirements), "installed": installed,
                                  "python": version, "failed": failed}) + "\n", encoding="utf-8")
    print(f"installed {installed} of {len(requirements)} declared Python packages", flush=True)
    return destination
