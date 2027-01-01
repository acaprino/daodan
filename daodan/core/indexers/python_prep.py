"""In-container Python wheel-only environment setup for `indexers/python.py`.

Runs inside Daodan's container during `prepare` behind the egress proxy: reads the declared manifests,
builds an inert wheel-only virtualenv with Daodan's pinned `uv` (`--only-binary :all:`, never building sdists
or running project code), and writes `environment.json` (for scip-python) plus `env-meta.json` (version,
packages, requirements, and any wheel/version gaps). The indexer supplies Daodan's copy of `packaging`.

`seconds` is the time uv has for all its work, less than the preparation has (`python.py`): the environment is then
always described, with each requirement the time did not reach among the `failed` ones.

    python3 python_prep.py <work> <root_rel> <manifests_json> <uv_bin> <venv_dir> <out_env> <out_meta> [python_ver [seconds]]
"""
from __future__ import annotations

import csv
import email.parser
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import time
import tomllib
from pathlib import Path

from packaging.requirements import InvalidRequirement, Requirement
from packaging.utils import canonicalize_name

PROJECT_FILES = {"uv": "uv.lock", "poetry": "poetry.lock"}  # looked for beside each `pyproject.toml` it is given


def _poetry_locked(lock_path: Path) -> list[str] | None:
    """Registry pins and their markers across all groups, or None for an unreadable lock.

    Shared with `engine_tools` on the host, where Poetry cannot run. Poetry 2.5.0's export plugin
    is absent from the container, so both wheel-only environments read the lock with `tomllib`.
    """
    try:
        data = tomllib.loads(lock_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    packages = data.get("package")
    if not isinstance(packages, list):
        return None
    out: list[str] = []
    for package in packages:
        if not isinstance(package, dict):
            continue
        name, version = package.get("name"), package.get("version")
        if not isinstance(name, str) or not name or not isinstance(version, str) or not version:
            continue
        source = package.get("source", {})
        if source:  # Includes private registries. A public index cannot stand in for the locked source.
            continue
        markers = package.get("markers")
        if isinstance(markers, dict):  # A group without a marker installs the package unconditionally.
            groups = package.get("groups") or list(markers)
            markers = None if any(group not in markers for group in groups) else " or ".join(
                f"({markers[group]})" for group in groups)
        out.append(f"{name}=={version}" + (f" ; {markers}" if isinstance(markers, str) and markers else ""))
    return out


def _uv_locked(lock_path: Path) -> list[str] | None:
    """`name==version` lines from a standalone `uv.lock`, or None if unreadable."""
    try:
        data = tomllib.loads(lock_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    packages = data.get("package")
    if not isinstance(packages, list):
        return None
    out: list[str] = []
    for item in packages:
        if not isinstance(item, dict):
            continue
        source = item.get("source")
        if isinstance(source, dict) and any(k in source for k in ("editable", "directory", "virtual")):
            continue
        if isinstance(item.get("name"), str) and isinstance(item.get("version"), str):
            out.append(f"{item['name']}=={item['version']}")
    return out


def _uv_env() -> dict[str, str]:
    strip_exact = {"UV_CONFIG_FILE", "UV_NO_BINARY", "UV_COMPILE_BYTECODE"}
    return {
        key: value
        for key, value in os.environ.items()
        if not key.upper().startswith(("PIP_", "PYTHON")) and key.upper() not in strip_exact
    }


def _declared_requirements(work_dir: Path, manifests: list[str], uv: str, env: dict[str, str],
                           requirements=(), uv_options=("--no-config",), poetry=None) -> list[str]:
    """Combine pip's parsed requirements with registry dependencies from pyproject and the locks."""
    lines = list(requirements)
    pyproject_dirs = {Path(rel).parent for rel in manifests if Path(rel).name == "pyproject.toml"}
    for rel in manifests:
        path = work_dir / rel
        if not path.is_file():
            continue
        if path.name == "pyproject.toml":
            exported: list[str] | None = None
            if (path.parent / "uv.lock").is_file():
                with tempfile.TemporaryDirectory(prefix="daodan-uv-export-") as copy_dir:
                    for item in ("pyproject.toml", "uv.lock"):
                        shutil.copyfile(path.parent / item, Path(copy_dir) / item)
                    try:
                        done = subprocess.run(
                            [
                                uv, "export", "--frozen", "--no-build", "--no-emit-project", "--no-emit-workspace",
                                "--all-groups", "--all-extras", "--no-hashes", "--no-header",
                                "--format", "requirements-txt", *uv_options,
                            ],
                            cwd=copy_dir, stdin=subprocess.DEVNULL, capture_output=True, text=True,
                            timeout=600, env=env,
                        )
                        exported = done.stdout.splitlines() if done.returncode == 0 else None
                    except subprocess.TimeoutExpired:
                        exported = None
            if exported is None and (path.parent / "poetry.lock").is_file():
                exported = _poetry_locked(path.parent / "poetry.lock")
            if exported is None:
                try:
                    data = tomllib.loads(path.read_text(encoding="utf-8"))
                except (OSError, ValueError):
                    data = {}
                project = data.get("project") or {}
                exported = [v for v in (project.get("dependencies") or ()) if isinstance(v, str)]
                for table in (project.get("optional-dependencies") or {}, data.get("dependency-groups") or {}):
                    if isinstance(table, dict):
                        for values in table.values():
                            if isinstance(values, list):
                                exported.extend(v for v in values if isinstance(v, str))
                selected = (poetry or {}).get(rel, {})
                if selected:
                    # Poetry can qualify a project dependency with a local path or a private source.
                    for line in exported:
                        try:
                            name = canonicalize_name(Requirement(line).name)
                        except InvalidRequirement:
                            continue
                        if name not in selected or selected[name]:
                            lines.append(line)
                    exported = [line for group in selected.values() for line in group]
            lines.extend(exported)
        elif path.name == "poetry.lock":
            if Path(rel).parent not in pyproject_dirs:
                lines.extend(_poetry_locked(path) or ())
        elif path.name == "uv.lock":
            if Path(rel).parent not in pyproject_dirs:
                lines.extend(_uv_locked(path) or ())
    kept = set()
    for line in lines:
        if "\n" in line or "\r" in line:
            continue
        try:
            requirement = Requirement(line)
        except InvalidRequirement:
            continue
        if requirement.url is None:
            kept.add(line.strip())
    return sorted(kept)


def _inert(venv: Path) -> None:
    """Remove `.pth` import lines and `sitecustomize`/`usercustomize` from `venv` site-packages."""
    for site in (*venv.glob("lib/python*/site-packages"), *venv.glob("lib64/python*/site-packages")):
        if not site.is_dir():
            continue
        for entry in site.iterdir():
            if entry.name.split(".", 1)[0] in ("sitecustomize", "usercustomize"):
                shutil.rmtree(entry) if entry.is_dir() else entry.unlink()
            elif entry.suffix == ".pth" and entry.is_file():
                try:
                    raw_lines = entry.read_bytes().decode("utf-8-sig").splitlines()
                except UnicodeDecodeError:
                    entry.unlink()
                    continue
                kept = [line for line in raw_lines if not line.startswith(("import ", "import\t"))]
                if kept != raw_lines:
                    entry.write_text("".join(f"{line}\n" for line in kept), encoding="utf-8")


def _packages(venv: Path) -> list[dict]:
    """Read `METADATA` and `RECORD` for each installed distribution in `venv`."""
    out: list[dict] = []
    for site in (*venv.glob("lib/python*/site-packages"), *venv.glob("lib64/python*/site-packages")):
        for info in sorted(site.glob("*.dist-info")):
            try:
                metadata = email.parser.HeaderParser().parsestr((info / "METADATA").read_text(encoding="utf-8"))
                record = (info / "RECORD").read_text(encoding="utf-8") if (info / "RECORD").is_file() else ""
            except (OSError, UnicodeError):
                continue
            if not metadata["Name"]:
                continue
            out.append({
                "name": metadata["Name"],
                "version": metadata["Version"],
                "files": [row[0] for row in csv.reader(record.splitlines()) if row],
            })
    return out


def _venv_python(venv: Path, markers: bool) -> tuple[str | None, dict]:
    """Ask the selected Python, isolated from the project and site modules, using Daodan's staged packaging."""
    py = venv / "bin" / "python"
    if py.is_file():
        probe = "import platform; print(platform.python_version())"
        if markers:
            probe = ("import json, sys; sys.path.insert(0, sys.argv[1]); "
                     "from packaging.markers import prepare_environment; "
                     "print(json.dumps(prepare_environment(context='requirement')))")
        try:
            done = subprocess.run(
                [str(py), "-I", "-S", "-c", probe, str(Path(__file__).parent)],
                stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=30,
            )
            if done.returncode == 0 and done.stdout.strip():
                if not markers:
                    return done.stdout.strip(), {}
                target = json.loads(done.stdout)
                if isinstance(target, dict) and target.get("python_full_version"):
                    return target["python_full_version"], target
        except (subprocess.TimeoutExpired, OSError, ValueError):
            pass
    cfg = venv / "pyvenv.cfg"
    if cfg.is_file():
        for line in cfg.read_text(encoding="utf-8", errors="replace").splitlines():
            key, sep, value = line.partition("=")
            if sep and key.strip() in ("version", "version_info") and value.strip():
                return value.strip().split()[0], {}
    return None, {}


def prepare(
    work_dir: Path,
    manifests: list[str],
    uv: str,
    venv: Path,
    out_env: Path,
    out_meta: Path,
    python_version: str = "",
    requirements=(),
    poetry=None,
    seconds: float = 1800,
) -> dict:
    """Create the container wheel-only venv and write `out_env` and `out_meta`, within `seconds`: all the requirements
    together first, in two thirds of the time left, as only that resolves them as one set; where that fails or takes
    longer, one by one over the wheels uv's cache already holds."""
    env = _uv_env()
    until = time.monotonic() + seconds

    def left(most: float = float("inf"), share: float = 1.0) -> float:
        return max(1.0, min(most, (until - time.monotonic()) * share))

    requirements = _declared_requirements(work_dir, manifests, uv, env, requirements, poetry=poetry)
    failed: list[dict[str, str]] = []
    python_unavailable: str | None = None

    if not requirements and not python_version:
        meta = {
            "python": platform.python_version(),
            "requirements": [],
            "packages": {},
            "failed": [],
            "python_unavailable": None,
        }
        out_env.parent.mkdir(parents=True, exist_ok=True)
        out_env.write_text("[]", encoding="utf-8")
        out_meta.write_text(json.dumps(meta), encoding="utf-8")
        return meta

    shutil.rmtree(venv, ignore_errors=True)
    venv.parent.mkdir(parents=True, exist_ok=True)
    target_py = python_version or "python3"
    packages: list[dict] = []
    ran_python: str | None = platform.python_version()
    target = {}
    try:
        try:
            made = subprocess.run(
                [uv, "venv", "--no-config", str(venv), "--python", target_py],
                cwd=str(venv.parent), stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=left(share=0.5),
                env=env,
            )
        except subprocess.TimeoutExpired as error:
            made, python_cut = None, f"timed out after {error.timeout:.0f}s"
        if (made is None or made.returncode != 0) and python_version:
            cause = python_cut if made is None else made.stderr.strip()[-400:]
            python_unavailable = f"uv could not provide Python {python_version}: {cause}"
            shutil.rmtree(venv, ignore_errors=True)
            try:
                made = subprocess.run(
                    [uv, "venv", "--no-config", str(venv), "--python", "python3"],
                    cwd=str(venv.parent), stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=left(600),
                    env=env,
                )
            except subprocess.TimeoutExpired:
                made = None

        if made is None or made.returncode != 0:
            shutil.rmtree(venv, ignore_errors=True)
            cause = "uv venv timed out" if made is None else " ".join(made.stderr.split())[-400:]
            failed.append({"requirement": "(venv)", "cause": cause})
        else:
            if requirements:
                req_file = venv / "daodan-requirements.txt"
                req_file.write_text("\n".join(requirements) + "\n", encoding="utf-8")

                def _install(*args: str, timeout: float) -> str | None:
                    """Why uv did not install `args`, None when it did."""
                    _inert(venv)
                    try:
                        done = subprocess.run(
                            [uv, "pip", "install", "--no-config", "--python", str(venv), "--only-binary", ":all:", *args],
                            cwd=str(venv.parent), stdin=subprocess.DEVNULL, capture_output=True, text=True,
                            timeout=timeout, env=env,
                        )
                    except subprocess.TimeoutExpired:
                        return f"uv pip install timed out after {timeout:.0f}s"
                    return " ".join(done.stderr.split())[-400:] or "uv failed" if done.returncode else None

                together = _install("-r", str(req_file), timeout=left(share=2 / 3))
                for req in requirements if together else ():
                    if time.monotonic() >= until:
                        cause = f"not tried: the {seconds:.0f}s for the packages were spent; all together: {together}"
                    else:
                        cause = _install(req, timeout=left(600))
                    if cause:
                        failed.append({"requirement": req, "cause": cause})
                if together and not failed:  # each alone goes in: what they hold together is not the set declared
                    failed.append({"requirement": "the requirements together", "cause": together})
                _inert(venv)
            packages = _packages(venv)
            actual, target = _venv_python(venv, any(Path(rel).name == "uv.lock" for rel in manifests))
            ran_python = actual or ran_python
    finally:
        meta = {
            "python": ran_python,
            **({"marker_environment": target} if target and not python_unavailable else {}),
            "requirements": requirements,
            "packages": {pkg["name"]: pkg["version"] for pkg in packages},
            "failed": failed,
            "python_unavailable": python_unavailable,
        }
        out_env.parent.mkdir(parents=True, exist_ok=True)
        out_env.write_text(json.dumps(packages), encoding="utf-8")
        out_meta.parent.mkdir(parents=True, exist_ok=True)
        out_meta.write_text(json.dumps(meta), encoding="utf-8")
    return meta


def main(argv: list[str]) -> int:
    work_dir = Path(argv[1])
    _root_rel = argv[2]
    inputs = json.loads(Path(argv[3]).read_text(encoding="utf-8"))
    uv_bin = argv[4]
    venv_dir = Path(argv[5])
    out_env = Path(argv[6])
    out_meta = Path(argv[7])
    python_version = argv[8] if len(argv) > 8 else ""
    prepare(work_dir, uv=uv_bin, venv=venv_dir, out_env=out_env, out_meta=out_meta, python_version=python_version,
            **({"seconds": float(argv[9])} if len(argv) > 9 else {}), **inputs)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
