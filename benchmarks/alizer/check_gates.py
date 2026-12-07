"""Repeat the offline Alizer commands on the isolated fixture and save raw stdout."""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import logging
import subprocess
import sys
import tarfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))

from daodan.core.container import Engine, lease, unavailable  # noqa: E402

IMAGE = "debian@sha256:e67eeead736ff7bbe258ef088bff683635c561b1fcfefad0806c1df4ab49ce0e"
ALIZER_SHA256 = "dc6384b353ac7c9c37532ab0334ce6786f683a350a4b30be12a381517ffe4d3f"
MAX_RUNS = 32
CONTAINER_SCRIPT = """
tar -xf - -C /tmp
chmod -R a-w /tmp/project
cd /tmp/project
timeout -k 2s 15s /tmp/alizer "$1" /tmp/project
test ! -e /tmp/alizer-project-executed
"""


def pack_fixture(binary: bytes) -> bytes:
    payload = io.BytesIO()
    with tarfile.open(fileobj=payload, mode="w") as archive:
        entry = tarfile.TarInfo("alizer")
        entry.size = len(binary)
        entry.mode = 0o755
        archive.addfile(entry, io.BytesIO(binary))
        archive.add(HERE / "fixtures" / "project", arcname="project")
    return payload.getvalue()


def sample(engine: Engine, payload: bytes, command: str) -> bytes:
    result = subprocess.run(
        [
            *engine.argv, "run", "--rm", "--pull=never", "--interactive", "--network=none",
            "--read-only", "--cap-drop=ALL", "--security-opt=no-new-privileges", "--tmpfs", "/tmp:exec",
            IMAGE, "/bin/sh", "-ec", CONTAINER_SCRIPT, "alizer-gates", command,
        ],
        input=payload, stdout=subprocess.PIPE, check=True, timeout=30,
    )
    if not isinstance(json.loads(result.stdout), list):
        raise ValueError(f"{command}: expected a JSON array")
    return result.stdout


def compare(engine: Engine, payload: bytes, command: str, output: Path) -> bool:
    start = time.monotonic()
    first = sample(engine, payload, command)
    for count in range(2, MAX_RUNS + 1):
        repeat = sample(engine, payload, command)
        if repeat != first:
            break

    (output / f"{command}-first.json").write_bytes(first)
    (output / f"{command}-repeat.json").write_bytes(repeat)
    matches = repeat == first
    logging.info(
        "%s: %s after %d runs (%.2f s), comparing run 1 with run %d",
        command, "same stdout" if matches else "different stdout", count, time.monotonic() - start, count,
    )
    return matches


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path, help="official Alizer v1.10.0 Linux amd64 executable")
    parser.add_argument("output", type=Path, help="a new directory for the four raw JSON files")
    args = parser.parse_args()
    if gap := unavailable():  # before the output folder is made: no engine can be had here
        raise SystemExit(f"{gap.cause}; {gap.remedy}")
    logging.basicConfig(level=logging.INFO, format="%(message)s")

    binary = args.binary.read_bytes()
    if hashlib.sha256(binary).hexdigest() != ALIZER_SHA256:
        parser.error("binary SHA-256 does not match the official release asset")
    payload = pack_fixture(binary)
    args.output.mkdir(parents=True, exist_ok=False)
    with lease() as engine:
        subprocess.run([*engine.argv, "pull", IMAGE], check=True, timeout=120)
        component_matches = compare(engine, payload, "component", args.output)
        analyze_matches = compare(engine, payload, "analyze", args.output)
    return 0 if component_matches and analyze_matches else 1


if __name__ == "__main__":
    sys.exit(main())
