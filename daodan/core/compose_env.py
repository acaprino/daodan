"""Use the pinned Compose CLI's compose-go/dotenv reader for service env files.

The host passes only public examples. The isolated reader also uses Daodan's pinned python-dotenv wheel
when a command needs original assignments. It never uses the project's Compose files, daemon or shell. Each file belongs to
a separate scratch service. Files cannot reference variables from one another. Compose's own project
environment takes precedence, including DOCKER_CONFIG, COMPOSE_PROJECT_NAME and SystemRoot on Windows.
"""
from __future__ import annotations

from configparser import ConfigParser
import fnmatch
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

ERROR = "Docker Compose could not resolve the .env files"


class Rejected(RuntimeError):
    """Compose refused the model. Never forward diagnostics containing file contents."""


def read(binary: Path, files: dict[str, bytes]) -> dict[str, dict[str, str]]:
    """One config call for the batch. Neither the file names nor the contents become CLI options."""
    timed_out = False
    try:
        with tempfile.TemporaryDirectory(prefix="daodan-env-") as directory:
            folder = Path(directory)
            (folder / "empty").touch()
            services = {}
            for number, content in enumerate(files.values()):
                filename = f"vars-{number}.env"
                (folder / filename).write_bytes(content)
                services[f"reader-{number}"] = {"image": "scratch", "env_file": [filename]}
            # Fix the project, working directory and config. Do not inherit host or run variables.
            env = {"DOCKER_CONFIG": "docker"}
            if os.name == "nt":
                env["SystemRoot"] = os.environ["SystemRoot"]
            done = subprocess.run(
                [str(binary.absolute()), "--env-file", "empty", "-p", "daodan", "-f", "-", "config", "--format", "json"],
                cwd=folder, env=env, input=json.dumps({"services": services}).encode(), stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL, timeout=60)
            if done.returncode > 0:
                raise Rejected(ERROR)
            if done.returncode == 0:
                # Compose cmd/compose/config.go doubles every dollar in interpolated output, even JSON.
                model = json.loads(done.stdout.replace(b"$$", b"$"))["services"]
                answer = {path: model[f"reader-{i}"].get("environment", {}) for i, path in enumerate(files)}
                if all(isinstance(row, dict) and all(key and isinstance(value, str) for key, value in row.items())
                       for row in answer.values()):
                    return answer
    except (ValueError, KeyError, TypeError, AttributeError):
        pass
    except subprocess.TimeoutExpired:
        timed_out = True
    # Even the exception's context must contain no diagnostics, which can include a private value.
    if timed_out:
        raise TimeoutError("Docker Compose timed out reading the environment files")
    raise RuntimeError(ERROR)


def working(binary: Path) -> bool:
    """Control: Compose accepts an empty file. A refusal of it is the environment's, not a file's."""
    try:
        read(binary, {"control": b""})
    except Rejected:
        return False
    return True


def accepted(binary: Path, files: dict[str, bytes], paths: list[str], rejected: bool = False) -> dict[str, dict[str, str]]:
    """Bisection: a rejected group is halved until each rejected file stands alone. `rejected` skips a known refusal."""
    if not paths:
        return {}
    if not rejected:
        try:
            return read(binary, {path: files[path] for path in paths})
        except Rejected:
            pass
    if len(paths) == 1:
        return {}
    half = len(paths) // 2
    return {**accepted(binary, files, paths[:half]), **accepted(binary, files, paths[half:])}


def unmasked(value: str) -> bool:
    """Keep boolean words and up to five ASCII digits for Compose ports."""
    return value.lower() in ConfigParser.BOOLEAN_STATES or (len(value) <= 5 and value.isascii() and value.isdecimal())


def placeholder(path: str, values: dict[str, str], *, structural: bool = True) -> str:
    """Write only resolved names, never comments or continuations. A path keeps Compose bind mounts valid."""
    prefix = f"./daodan-dotenv-{path.encode().hex()}-"
    return "".join(f"{key}={value if not value or (structural and unmasked(value)) else prefix + key.encode().hex()}\n"
                   for key, value in sorted(values.items()))


def selected_file(data: bytes, keys: list[str], values: dict[str, str]) -> str:
    """Compose flattens assignments. Preserve the loader's tokens, omitting comments and all other keys."""
    from dotenv import parser
    from dotenv.variables import Variable, parse_variables

    class Assignment(parser.Reader):
        # python-dotenv 1.2.2 parser.py includes comments in Binding.original, even for an unquoted value.
        def read_regex(self, regex):
            if regex is parser._unquoted_value:
                self.unquoted = self.position.chars
            if regex is parser._comment:
                self.end = self.position.chars
            if regex is parser._end_of_line:
                self.eol = self.position.chars
            return super().read_regex(regex)

    reader = Assignment(io.StringIO(data.decode("utf-8")))
    selected = {}
    while reader.has_next():
        reader.unquoted = None
        binding = parser.parse_binding(reader)
        if binding.error:
            raise Rejected(ERROR)
        if binding.key not in keys:
            continue
        if binding.key in selected or binding.value is None or any(
                isinstance(ref, Variable) and ref.name in values and ref.name not in keys
                for ref in parse_variables(binding.value)):
            raise Rejected(ERROR)
        end = reader.end if reader.unquoted is None else reader.unquoted + len(binding.value)
        selected[binding.key] = reader.string[reader.mark.chars:end] + reader.string[reader.eol:reader.position.chars]
    if set(selected) != set(keys):
        raise Rejected(ERROR)
    return "".join(selected.values())


def public(found, seconds, patterns):
    wanted = {value.encode("utf-8", "replace") for held in found.values() for value in held.values() if value}
    held, until = set(), time.monotonic() + seconds
    for top, _, names in os.walk("."):
        for name in names:
            if not wanted or time.monotonic() >= until:  # what is not read in time stays secret
                return held
            if any(fnmatch.fnmatch(name.lower(), pattern) for pattern in patterns):
                continue
            rel = os.path.relpath(os.path.join(top, name), ".").replace(os.sep, "/")
            seen = {value for value in wanted if value in rel.encode("utf-8", "replace")}
            tail = b""
            try:
                with open(rel, "rb") as handle:
                    while wanted - seen and time.monotonic() < until and (piece := handle.read(1 << 20)):
                        data = tail + piece
                        seen |= {value for value in wanted - seen if value in data}
                        keep = max(map(len, wanted - seen), default=1) - 1
                        tail = data[len(data) - keep:] if keep else b""
            except OSError:  # a file it cannot read publishes nothing
                pass
            held, wanted = held | seen, wanted - seen
    return held


def resolve(patterns) -> None:
    """In the reader container, with an absolute or run-relative executable supplied by Daodan."""
    binary, count = Path(sys.argv[1]), int(sys.argv[2])
    paths = sys.argv[3:]
    try:
        files = {path: Path(path).read_bytes() for path in paths}
        try:
            found = read(binary, files)
        except Rejected:
            if not working(binary):
                sys.exit(3)
            if count == len(paths):
                raise
            # Only published examples may fail independently. Private files must all resolve.
            found = read(binary, {p: files[p] for p in paths[:count]}) if count else {}
            found.update(accepted(binary, files, paths[count:], rejected=True))
    except RuntimeError:
        sys.exit(2)
    except OSError:
        sys.exit(3)
    blind = os.environ.get("DAODAN_BLIND")
    if requested := os.environ.get("DAODAN_FILES"):
        # Resolve just this package from the verified wheel staged outside /work. Keep Python's isolated path.
        from importlib.util import module_from_spec
        from zipimport import zipimporter

        spec = zipimporter(str(binary.with_name("python-dotenv.whl"))).find_spec("dotenv")
        if spec is None or spec.loader is None:
            sys.exit(4)
        module = module_from_spec(spec)
        sys.modules[spec.name] = module
        spec.loader.exec_module(module)
        try:
            selection = json.loads(requested)
            chosen = {p: selected_file(files[p], keys, found[p]) for p, keys in selection.items()}
            # A different interpretation or a missing interpolation dependency cannot be delivered faithfully.
            if read(binary, {p: text.encode() for p, text in chosen.items()}) != {
                    p: {key: found[p][key] for key in keys} for p, keys in selection.items()}:
                raise Rejected(ERROR)
        except (KeyError, ValueError, Rejected):
            sys.exit(4)
        print("@@daodan-files " + json.dumps(chosen))
    print("@@daodan-dotenv " + json.dumps({} if blind else found))
    structural = not os.environ.get("DAODAN_SCOPED")
    print("@@daodan-named " + json.dumps({p: placeholder(p, found[p], structural=structural) if p in found else None
                                        for p in paths}))
    if not blind and os.environ.get("DAODAN_PUBLIC"):
        held = public(found, float(os.environ["DAODAN_PUBLIC"]), patterns)
        print("@@daodan-public " + json.dumps(sorted(value.decode("utf-8", "replace") for value in held)))
