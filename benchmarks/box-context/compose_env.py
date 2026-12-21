"""Ask Docker Compose itself which environment files a project's services read, where a Compose file names one.

    modal run tests/modal_pytest.py --command "python benchmarks/box-context/compose_env.py /tmp/work <case> ... \
        --out benchmarks/box-context/results/compose-env.json" --fetch benchmarks/box-context/results/compose-env.json

Only on Modal: Compose is a tool of the project, which runs in a container and never on this machine. It needs no
engine and starts nothing: `docker-compose -f <file> config --format json` (the binary of `premap/compose.DOWNLOAD`,
checked by its sha256) reads the files and prints the model `up` would start.

Each case is fetched at its commit (`cases.fetched`). Per Compose file whose services name an `env_file` (the command
nodes): `declared`, each file with whether the project carries it; `config`, Compose's exit code, its last line where
it fails, and per service the environment files of its model (relative to the project) and how many variables its
`environment` holds. Where it fails and a file it misses has one example beside it (`secrets.filter_env_paths`), `with_example`
is the same after the example is copied to the missing name, the copy removed afterwards: whether the pair is what
the start needs. No value of a variable is kept.
"""
from __future__ import annotations

import argparse
import json
import os
import posixpath
import shutil
import subprocess
import tempfile
from pathlib import Path

import cases
from daodan import secrets
from daodan.core import preparation, source_files
from daodan.core.premap import command_nodes, compose

SECONDS = 120


def _declared(node: dict) -> list[str]:
    """The environment files a Compose service's node names, as written."""
    for _line, said in node["runs"]:
        field, _, value = said.partition(": ")
        if field == "env_file":  # a path, or a list of paths and of mappings with a `path`
            held = json.loads(value) if value.startswith("[") else [value]
            return [one["path"] if isinstance(one, dict) else one for one in held]
    return []


def _config(binary: Path, project: Path, rel: str, home: str) -> dict:
    folder = project / posixpath.dirname(rel)
    try:
        done = subprocess.run([str(binary), "-f", posixpath.basename(rel), "config", "--format", "json"], cwd=folder,
                              capture_output=True, text=True, timeout=SECONDS, stdin=subprocess.DEVNULL,
                              env={"PATH": os.environ.get("PATH", ""), "HOME": home})
    except subprocess.TimeoutExpired:
        return {"exit": None, "error": f"no answer in {SECONDS} s"}
    if done.returncode:
        lines = [line for line in done.stderr.replace(str(project), ".").splitlines() if line.strip()]
        return {"exit": done.returncode, "error": lines[-1][:400] if lines else ""}
    services = {}
    for name, service in (json.loads(done.stdout).get("services") or {}).items():
        files = [one["path"] if isinstance(one, dict) else one for one in service.get("env_file") or ()]
        services[name] = {"env_file": [os.path.relpath(path, project).replace(os.sep, "/") for path in files],
                          "environment": len(service.get("environment") or {})}
    return {"exit": 0, "services": {name: held for name, held in services.items()
                                    if held["env_file"] or held["environment"]}}


def asked(case: str, work: Path, binary: Path, home: str) -> dict:
    project = cases.fetched(case, work)
    tracked_list, _ = source_files.git_tracked(project)
    tracked = set(tracked_list)
    examples = [rel for rel, example in secrets.filter_env_paths(tracked_list) if example]
    rows = []
    for rel in sorted(rel for rel in tracked if compose.is_compose_file(posixpath.basename(rel))):
        try:
            nodes = command_nodes.read(rel, source_files.read_text(project / rel))[0]
        except (OSError, ValueError):
            continue
        named = {posixpath.normpath(posixpath.join(posixpath.dirname(rel), name))
                 for node in nodes for name in _declared(node) if isinstance(name, str) and "$" not in name}
        if not named:
            continue
        row = {"file": rel, "declared": {path: path in tracked for path in sorted(named)},
               "config": _config(binary, project, rel, home)}
        pairs = {}
        root_real = project.resolve()
        for path in sorted(path for path, carried in row["declared"].items() if not carried):
            beside = [one for one in examples if posixpath.dirname(one) == posixpath.dirname(path)]
            target = project / path
            if len(beside) == 1 and not os.path.lexists(target):
                src = project / beside[0]
                if (not src.is_symlink() and target.parent.resolve().is_relative_to(root_real)
                        and src.resolve().is_relative_to(root_real)):
                    pairs[path] = beside[0]
        if row["config"]["exit"] and pairs:
            try:
                for path, example in pairs.items():
                    shutil.copyfile(project / example, project / path)
                row["with_example"] = {"copied": pairs, **_config(binary, project, rel, home)}
            finally:
                for path in pairs:
                    (project / path).unlink(missing_ok=True)
        rows.append(row)
    return {"case": case, "files": rows}


if __name__ == "__main__":
    if not (os.environ.get("MODAL_TASK_ID") or os.environ.get("MODAL_ENVIRONMENT")):
        raise SystemExit("run compose_env.py on Modal only")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("names", nargs="+")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    binary = preparation.fetched(*compose.DOWNLOAD, "docker-compose")
    binary.chmod(0o755)
    with tempfile.TemporaryDirectory() as home:
        result = [asked(case, args.work.resolve(), binary, home) for case in args.names]
    for row in result:
        for one in row["files"]:
            print(row["case"], one["file"], one["declared"], one["config"].get("exit"),
                  one["config"].get("error") or one["config"].get("services"),
                  one.get("with_example", ""), flush=True)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
